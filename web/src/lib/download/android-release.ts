import "server-only";

import { z } from "zod";

import {
  ANDROID_RELEASE_BUCKET,
  ANDROID_RELEASE_FILE_PATH_PATTERN,
  type AndroidReleaseInfo,
  type AndroidReleaseState,
} from "./android-apk";

export const ANDROID_RELEASE_METADATA_TIMEOUT_MS = 10_000;

const RELEASES_TABLE = "app_releases";
const MAX_METADATA_RESPONSE_BYTES = 64 * 1024;
const MAX_SUPABASE_ANON_KEY_LENGTH = 8192;
const MAX_FILE_SIZE_BYTES = 1024 * 1024 * 1024;

const RELEASE_SELECT_COLUMNS = [
  "id",
  "platform",
  "version_code",
  "version_name",
  "file_path",
  "file_size",
  "sha256",
  "min_sdk",
  "release_notes",
  "is_active",
  "published_at",
  "created_at",
].join(",");

export interface AndroidReleaseSupabaseConfig {
  readonly supabaseUrl: string;
  readonly anonKey: string;
}

export type AndroidReleaseSupabaseConfigResult =
  | {
      readonly status: "configured";
      readonly config: AndroidReleaseSupabaseConfig;
    }
  | { readonly status: "not-configured" }
  | { readonly status: "invalid" };

function parseSupabaseProjectUrl(rawValue: string): string | null {
  const value = rawValue.trim();
  if (!value) {
    return null;
  }

  try {
    const url = new URL(value);
    if (url.protocol !== "https:") {
      return null;
    }
    if (!url.hostname || url.username || url.password) {
      return null;
    }
    if (url.search || url.hash) {
      return null;
    }
    if (url.pathname !== "/" && url.pathname !== "") {
      return null;
    }
    return url.origin;
  } catch {
    return null;
  }
}

/**
 * Defense in depth: the website only needs a read-only anon/publishable key
 * constrained by RLS. Reject service-role-like keys without echoing the value.
 */
function isServiceRoleLikeKey(value: string): boolean {
  if (/^sb_secret_/.test(value)) {
    return true;
  }

  const parts = value.split(".");
  if (parts.length !== 3) {
    return false;
  }

  try {
    const normalized = parts[1].replace(/-/g, "+").replace(/_/g, "/");
    const padded = normalized.padEnd(
      normalized.length + ((4 - (normalized.length % 4)) % 4),
      "=",
    );
    const payload: unknown = JSON.parse(
      Buffer.from(padded, "base64").toString("utf8"),
    );
    return (
      typeof payload === "object" &&
      payload !== null &&
      (payload as { role?: unknown }).role === "service_role"
    );
  } catch {
    return false;
  }
}

export function readAndroidReleaseSupabaseConfig(
  env: Readonly<Record<string, string | undefined>> = process.env,
): AndroidReleaseSupabaseConfigResult {
  const rawUrl = env.SUPABASE_URL?.trim();
  const rawKey = env.SUPABASE_ANON_KEY?.trim();

  if (!rawUrl && !rawKey) {
    return { status: "not-configured" };
  }
  if (!rawUrl || !rawKey) {
    return { status: "invalid" };
  }

  const supabaseUrl = parseSupabaseProjectUrl(rawUrl);
  if (!supabaseUrl) {
    return { status: "invalid" };
  }

  if (
    rawKey.length > MAX_SUPABASE_ANON_KEY_LENGTH ||
    /[\s\u0000-\u001f\u007f]/.test(rawKey) ||
    isServiceRoleLikeKey(rawKey)
  ) {
    return { status: "invalid" };
  }

  return {
    status: "configured",
    config: { supabaseUrl, anonKey: rawKey },
  };
}

const releaseRowSchema = z.object({
  id: z.guid(),
  platform: z.literal("android"),
  version_code: z.number().int().positive().max(2_147_483_647),
  version_name: z.string().trim().min(1).max(64),
  file_path: z
    .string()
    .max(256)
    .regex(ANDROID_RELEASE_FILE_PATH_PATTERN),
  file_size: z.number().int().positive().max(MAX_FILE_SIZE_BYTES),
  sha256: z.string().regex(/^[0-9a-f]{64}$/),
  min_sdk: z.number().int().min(1).max(100),
  release_notes: z.string().max(5000).nullable(),
  is_active: z.literal(true),
  published_at: z.iso.datetime({ offset: true }),
  created_at: z.iso.datetime({ offset: true }),
});

const releaseListSchema = z.array(releaseRowSchema).max(1);

export function buildAndroidReleaseDownloadUrl(
  supabaseUrl: string,
  filePath: string,
): string {
  const parsedBaseUrl = parseSupabaseProjectUrl(supabaseUrl);
  if (!parsedBaseUrl) {
    throw new Error("Invalid Supabase project URL.");
  }
  if (!ANDROID_RELEASE_FILE_PATH_PATTERN.test(filePath)) {
    throw new Error("Invalid Android release file path.");
  }

  const encodedPath = filePath
    .split("/")
    .map((segment) => encodeURIComponent(segment))
    .join("/");
  const downloadUrl = new URL(
    `/storage/v1/object/public/${ANDROID_RELEASE_BUCKET}/${encodedPath}`,
    parsedBaseUrl,
  );

  if (
    downloadUrl.protocol !== "https:" ||
    downloadUrl.origin !== parsedBaseUrl ||
    downloadUrl.search ||
    downloadUrl.hash ||
    !downloadUrl.pathname.endsWith(".apk")
  ) {
    throw new Error("Invalid Android release download URL.");
  }

  return downloadUrl.toString();
}

function warnMetadataIssue(
  message: string,
  metadata?: Record<string, string | number>,
): void {
  if (metadata) {
    console.warn(`[android-release] ${message}`, metadata);
    return;
  }
  console.warn(`[android-release] ${message}`);
}

export interface GetActiveAndroidReleaseOptions {
  readonly env?: Readonly<Record<string, string | undefined>>;
  readonly fetchImpl?: typeof fetch;
  readonly now?: Date;
}

/**
 * Reads the active published Android release using a server-only Supabase
 * anon/publishable key. RLS on public.app_releases only exposes the active,
 * already-published row. Never throws to the page; returns an explicit state.
 */
export async function getActiveAndroidRelease(
  options: GetActiveAndroidReleaseOptions = {},
): Promise<AndroidReleaseState> {
  const configResult = readAndroidReleaseSupabaseConfig(options.env);
  if (configResult.status === "not-configured") {
    return { status: "unavailable", reason: "not-configured" };
  }
  if (configResult.status === "invalid") {
    warnMetadataIssue("release metadata configuration is invalid");
    return { status: "error" };
  }

  const now = options.now ?? new Date();
  if (Number.isNaN(now.getTime())) {
    warnMetadataIssue("release metadata reference time is invalid");
    return { status: "error" };
  }

  const { supabaseUrl, anonKey } = configResult.config;
  const endpoint = new URL(`/rest/v1/${RELEASES_TABLE}`, supabaseUrl);
  endpoint.search = new URLSearchParams({
    select: RELEASE_SELECT_COLUMNS,
    platform: "eq.android",
    is_active: "eq.true",
    published_at: `lte.${now.toISOString()}`,
    order: "published_at.desc,created_at.desc,version_code.desc",
    limit: "1",
  }).toString();

  const fetchImpl = options.fetchImpl ?? fetch;
  const controller = new AbortController();
  const timer = setTimeout(
    () => controller.abort(),
    ANDROID_RELEASE_METADATA_TIMEOUT_MS,
  );

  let response: Response;
  let bodyText: string;
  try {
    response = await fetchImpl(endpoint.toString(), {
      method: "GET",
      headers: {
        Accept: "application/json",
        apikey: anonKey,
        Authorization: `Bearer ${anonKey}`,
      },
      cache: "no-store",
      redirect: "error",
      signal: controller.signal,
    });
    bodyText = await response.text();
  } catch {
    warnMetadataIssue("release metadata request failed");
    return { status: "error" };
  } finally {
    clearTimeout(timer);
  }

  if (response.status !== 200) {
    warnMetadataIssue("release metadata request returned an unexpected status", {
      status: response.status,
    });
    return { status: "error" };
  }
  if (bodyText.length > MAX_METADATA_RESPONSE_BYTES) {
    warnMetadataIssue("release metadata response exceeded the size limit");
    return { status: "error" };
  }

  let parsedBody: unknown;
  try {
    parsedBody = JSON.parse(bodyText);
  } catch {
    warnMetadataIssue("release metadata response was not valid JSON");
    return { status: "error" };
  }

  const parsed = releaseListSchema.safeParse(parsedBody);
  if (!parsed.success) {
    warnMetadataIssue("release metadata response did not match the expected schema");
    return { status: "error" };
  }

  if (parsed.data.length === 0) {
    return { status: "unavailable", reason: "no-active-release" };
  }

  const row = parsed.data[0];
  if (Date.parse(row.published_at) > now.getTime()) {
    warnMetadataIssue("active release metadata is not published yet");
    return { status: "error" };
  }

  let downloadUrl: string;
  try {
    downloadUrl = buildAndroidReleaseDownloadUrl(
      supabaseUrl,
      row.file_path,
    );
  } catch {
    warnMetadataIssue("active release metadata produced an invalid download URL");
    return { status: "error" };
  }

  const fileName = row.file_path.slice(row.file_path.lastIndexOf("/") + 1);
  const release: AndroidReleaseInfo = {
    versionCode: row.version_code,
    versionName: row.version_name,
    filePath: row.file_path,
    fileName,
    fileSize: row.file_size,
    sha256: row.sha256,
    minSdk: row.min_sdk,
    releaseNotes: row.release_notes,
    publishedAt: row.published_at,
    downloadUrl,
  };

  return { status: "available", release };
}
