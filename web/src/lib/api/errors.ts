import type { SyncRevisionConflict } from "./schemas";
import {
  collapseWhitespace,
  redactSecrets,
  sanitizeLogString,
  truncateText,
} from "./logging";

export type ApiErrorKind =
  | "configuration"
  | "timeout"
  | "network"
  | "http"
  | "invalid_response";

export type ApiErrorCode =
  | "API_CONFIGURATION_ERROR"
  | "API_TIMEOUT"
  | "API_REQUEST_ABORTED"
  | "API_NETWORK_ERROR"
  | "API_HTTP_ERROR"
  | "API_INVALID_RESPONSE"
  | "REVISION_CONFLICT";

export interface ApiValidationIssue {
  readonly path: string;
  readonly message: string;
  readonly type?: string;
}

export interface ApiErrorParams {
  readonly kind: ApiErrorKind;
  readonly code: ApiErrorCode;
  readonly message: string;
  readonly status?: number;
  readonly detail?: string;
  readonly issues?: readonly ApiValidationIssue[];
  readonly conflict?: SyncRevisionConflict;
  readonly requestId?: string;
}

export class ApiError extends Error {
  readonly kind: ApiErrorKind;
  readonly code: ApiErrorCode;
  readonly status?: number;
  readonly detail?: string;
  readonly issues?: readonly ApiValidationIssue[];
  readonly conflict?: SyncRevisionConflict;
  readonly requestId?: string;

  constructor(params: ApiErrorParams) {
    super(sanitizeLogString(params.message));
    this.name = "ApiError";
    this.kind = params.kind;
    this.code = params.code;
    this.status = params.status;
    this.detail = params.detail;
    this.issues = params.issues;
    this.conflict = params.conflict;
    this.requestId = params.requestId;
  }

  get isRevisionConflict(): boolean {
    return this.code === "REVISION_CONFLICT" && this.conflict !== undefined;
  }
}

export function sanitizeErrorDetail(value: string): string {
  return truncateText(
    collapseWhitespace(redactSecrets(value)),
    300,
  );
}

export function normalizeZodIssues(
  issues: ReadonlyArray<{ path: ReadonlyArray<PropertyKey>; message: string; code?: string }>,
): ApiValidationIssue[] {
  return issues.map((issue) => ({
    path: issue.path.map(String).join("."),
    message: sanitizeErrorDetail(issue.message),
    ...(issue.code ? { type: issue.code } : {}),
  }));
}

export function extractFastApiValidationIssues(
  detail: unknown,
): ApiValidationIssue[] | undefined {
  if (!Array.isArray(detail)) {
    return undefined;
  }

  const issues: ApiValidationIssue[] = [];
  for (const entry of detail) {
    if (typeof entry !== "object" || entry === null) {
      continue;
    }
    const record = entry as Record<string, unknown>;
    if (typeof record.msg !== "string") {
      continue;
    }
    const path = Array.isArray(record.loc)
      ? record.loc.map(String).join(".")
      : "";
    issues.push({
      path,
      message: sanitizeErrorDetail(record.msg),
      ...(typeof record.type === "string" ? { type: record.type } : {}),
    });
  }

  return issues.length > 0 ? issues : undefined;
}
