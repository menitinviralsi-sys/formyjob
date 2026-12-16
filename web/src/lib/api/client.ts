import "server-only";

import type { ZodType } from "zod";

import {
  getApiBaseUrl,
  getApiRequestTimeoutMs,
  MAX_API_REQUEST_TIMEOUT_MS,
} from "../env/server";

import { normalizeClientIp } from "./client-ip";
import {
  ApiError,
  extractFastApiValidationIssues,
  normalizeZodIssues,
  sanitizeErrorDetail,
} from "./errors";
import {
  createConsoleApiLogger,
  sanitizeForLogging,
  type ApiLogger,
} from "./logging";
import { syncRevisionConflictSchema } from "./schemas";
import {
  buildApiUrl,
  normalizeApiBaseUrl,
  normalizeApiPath,
  type ApiQuery,
} from "./url";

export type ApiMethod = "GET" | "POST" | "PATCH" | "DELETE";

export interface ApiRequestOptionsBase {
  readonly method: ApiMethod;
  readonly path: string;
  readonly query?: ApiQuery;
  readonly body?: unknown;
  readonly accessToken?: string;
  readonly clientIp?: string;
  readonly signal?: AbortSignal;
  readonly timeoutMs?: number;
}

export interface ApiJsonRequestOptions<T> extends ApiRequestOptionsBase {
  readonly schema: ZodType<T>;
}

export interface ApiEmptyRequestOptions extends ApiRequestOptionsBase {
  readonly expectNoContent: true;
}

export interface ApiClient {
  request<T>(options: ApiJsonRequestOptions<T>): Promise<T>;
  requestVoid(options: ApiEmptyRequestOptions): Promise<void>;
}

export interface CreateApiClientOptions {
  readonly baseUrl?: string;
  readonly timeoutMs?: number;
  readonly fetchImpl?: typeof fetch;
  readonly logger?: ApiLogger;
}

interface FailedRequestContext {
  readonly method: ApiMethod;
  readonly path: string;
  readonly startedAt: number;
  readonly logger: ApiLogger;
}

function configurationError(message: string): ApiError {
  return new ApiError({
    kind: "configuration",
    code: "API_CONFIGURATION_ERROR",
    message,
  });
}

function validateTimeoutMs(timeoutMs: number): number {
  if (
    !Number.isInteger(timeoutMs) ||
    timeoutMs < 1 ||
    timeoutMs > MAX_API_REQUEST_TIMEOUT_MS
  ) {
    throw configurationError(
      `API request timeout must be an integer between 1 and ${MAX_API_REQUEST_TIMEOUT_MS} milliseconds.`,
    );
  }
  return timeoutMs;
}

function validateAccessToken(accessToken: string | undefined): string | undefined {
  if (accessToken === undefined) {
    return undefined;
  }
  if (
    typeof accessToken !== "string" ||
    accessToken.trim().length === 0 ||
    /[\s\u0000-\u001f\u007f]/.test(accessToken)
  ) {
    throw configurationError(
      "Access token must be a non-empty string without whitespace or control characters.",
    );
  }
  return accessToken;
}

function serializeRequestBody(body: unknown): string | undefined {
  if (body === undefined) {
    return undefined;
  }
  try {
    const serialized = JSON.stringify(body);
    if (serialized === undefined) {
      throw new Error("Body cannot be serialized.");
    }
    return serialized;
  } catch {
    throw configurationError("Request body could not be serialized to JSON.");
  }
}

function readRequestId(headers: Headers): string | undefined {
  const candidate = headers.get("x-request-id") ?? headers.get("cf-ray");
  if (!candidate || !/^[A-Za-z0-9._:-]{1,128}$/.test(candidate)) {
    return undefined;
  }
  return candidate;
}

function mapHttpError(input: {
  method: ApiMethod;
  path: string;
  status: number;
  contentType: string | null;
  rawBody: string;
  requestId?: string;
}): ApiError {
  const { method, path, status, contentType, rawBody, requestId } = input;
  const prefix = `${method} ${path} failed with HTTP ${status}`;
  const trimmedBody = rawBody.trim();

  if (!trimmedBody) {
    return new ApiError({
      kind: "http",
      code: "API_HTTP_ERROR",
      status,
      message: `${prefix}.`,
      requestId,
    });
  }

  const normalizedContentType = contentType?.toLowerCase() ?? "";
  const isJson =
    normalizedContentType.includes("application/json") ||
    normalizedContentType.includes("+json");

  if (!isJson) {
    const detail = "Upstream returned a non-JSON error response.";
    return new ApiError({
      kind: "http",
      code: "API_HTTP_ERROR",
      status,
      detail,
      message: `${prefix}: ${detail}`,
      requestId,
    });
  }

  let parsed: unknown;
  try {
    parsed = JSON.parse(trimmedBody);
  } catch {
    const detail = "Upstream returned an invalid JSON error response.";
    return new ApiError({
      kind: "http",
      code: "API_HTTP_ERROR",
      status,
      detail,
      message: `${prefix}: ${detail}`,
      requestId,
    });
  }

  if (typeof parsed === "object" && parsed !== null) {
    const record = parsed as Record<string, unknown>;

    if (record.error_code === "REVISION_CONFLICT") {
      const conflict = syncRevisionConflictSchema.safeParse(record);
      if (conflict.success) {
        return new ApiError({
          kind: "http",
          code: "REVISION_CONFLICT",
          status,
          detail: "Revision conflict",
          conflict: conflict.data,
          message: `${prefix}: revision conflict.`,
          requestId,
        });
      }
    }

    if (typeof record.detail === "string") {
      const detail = sanitizeErrorDetail(record.detail);
      return new ApiError({
        kind: "http",
        code: "API_HTTP_ERROR",
        status,
        detail,
        message: detail ? `${prefix}: ${detail}` : `${prefix}.`,
        requestId,
      });
    }

    const issues = extractFastApiValidationIssues(record.detail);
    if (issues) {
      const detail = "Request validation failed.";
      return new ApiError({
        kind: "http",
        code: "API_HTTP_ERROR",
        status,
        detail,
        issues,
        message: `${prefix}: ${detail}`,
        requestId,
      });
    }
  }

  const detail = "Upstream returned an unexpected error payload.";
  return new ApiError({
    kind: "http",
    code: "API_HTTP_ERROR",
    status,
    detail,
    message: `${prefix}: ${detail}`,
    requestId,
  });
}

function logRequestFailure(
  context: FailedRequestContext,
  error: ApiError,
  status?: number,
): void {
  const metadata = sanitizeForLogging({
    method: context.method,
    path: context.path,
    status,
    errorKind: error.kind,
    errorCode: error.code,
    requestId: error.requestId,
    durationMs: Date.now() - context.startedAt,
  }) as Record<string, unknown>;

  if (status !== undefined && status >= 400 && status < 500) {
    context.logger.warn("FormyJob API request failed", metadata);
  } else {
    context.logger.error("FormyJob API request failed", metadata);
  }
}

function createAbortError(method: ApiMethod, path: string): ApiError {
  return new ApiError({
    kind: "network",
    code: "API_REQUEST_ABORTED",
    message: `${method} ${path} request was aborted.`,
  });
}

function invalidResponseError(input: {
  method: ApiMethod;
  path: string;
  status?: number;
  requestId?: string;
  message: string;
  issues?: ReturnType<typeof normalizeZodIssues>;
}): ApiError {
  return new ApiError({
    kind: "invalid_response",
    code: "API_INVALID_RESPONSE",
    message: `${input.method} ${input.path}: ${input.message}`,
    status: input.status,
    issues: input.issues,
    requestId: input.requestId,
  });
}

export function createApiClient(
  options: CreateApiClientOptions = {},
): ApiClient {
  let rawBaseUrl: string;
  try {
    rawBaseUrl = options.baseUrl ?? getApiBaseUrl();
  } catch {
    throw configurationError(
      "API_BASE_URL is required before server-side API integration can run.",
    );
  }

  const baseUrl = normalizeApiBaseUrl(rawBaseUrl);
  const defaultTimeoutMs = validateTimeoutMs(
    options.timeoutMs ?? getApiRequestTimeoutMs(),
  );
  const fetchImpl: typeof fetch =
    options.fetchImpl ?? ((input, init) => fetch(input, init));
  const logger = options.logger ?? createConsoleApiLogger();

  async function execute(options: {
    readonly method: ApiMethod;
    readonly path: string;
    readonly query?: ApiQuery;
    readonly body?: unknown;
    readonly accessToken?: string;
    readonly clientIp?: string;
    readonly signal?: AbortSignal;
    readonly timeoutMs?: number;
    readonly expectNoContent: boolean;
    readonly schema?: ZodType;
  }): Promise<unknown> {
    const method = options.method;
    const normalizedPath = normalizeApiPath(options.path);
    const url = buildApiUrl(baseUrl, normalizedPath, options.query);
    const timeoutMs = validateTimeoutMs(options.timeoutMs ?? defaultTimeoutMs);
    const accessToken = validateAccessToken(options.accessToken);
    const clientIp =
      options.clientIp === undefined
        ? undefined
        : normalizeClientIp(options.clientIp);
    const bodyText = serializeRequestBody(options.body);

    if (options.signal?.aborted) {
      throw createAbortError(method, normalizedPath);
    }

    const headers: Record<string, string> = {
      Accept: "application/json",
    };
    if (bodyText !== undefined) {
      headers["Content-Type"] = "application/json";
    }
    if (accessToken !== undefined) {
      headers.Authorization = `Bearer ${accessToken}`;
    }
    if (clientIp !== undefined) {
      headers["CF-Connecting-IP"] = clientIp;
    }

    const controller = new AbortController();
    const startedAt = Date.now();
    const logContext: FailedRequestContext = {
      method,
      path: normalizedPath,
      startedAt,
      logger,
    };
    let timer: ReturnType<typeof setTimeout> | undefined;
    let timedOut = false;
    let timeoutError: ApiError | undefined;
    let rejectAbort: ((error: ApiError) => void) | undefined;

    const abortPromise = new Promise<never>((_resolve, reject) => {
      rejectAbort = reject;
    });

    const externalSignal = options.signal;
    const onExternalAbort = () => {
      controller.abort();
      rejectAbort?.(createAbortError(method, normalizedPath));
    };
    externalSignal?.addEventListener("abort", onExternalAbort, { once: true });

    const timeoutPromise = new Promise<never>((_resolve, reject) => {
      timer = setTimeout(() => {
        timedOut = true;
        timeoutError = new ApiError({
          kind: "timeout",
          code: "API_TIMEOUT",
          message: `${method} ${normalizedPath} timed out after ${timeoutMs} ms.`,
        });
        controller.abort();
        reject(timeoutError);
      }, timeoutMs);
    });

    try {
      let response: Response;
      let rawBody = "";

      try {
        response = await Promise.race([
          fetchImpl(url, {
            method,
            headers,
            body: bodyText,
            signal: controller.signal,
            cache: "no-store",
            redirect: "error",
          }),
          timeoutPromise,
          abortPromise,
        ]);
        if (response.status !== 204) {
          rawBody = await Promise.race([
            response.text(),
            timeoutPromise,
            abortPromise,
          ]);
        }
      } catch (error) {
        let apiError: ApiError;
        if (error instanceof ApiError) {
          apiError = error;
        } else if (timedOut && timeoutError) {
          apiError = timeoutError;
        } else if (externalSignal?.aborted) {
          apiError = createAbortError(method, normalizedPath);
        } else {
          apiError = new ApiError({
            kind: "network",
            code: "API_NETWORK_ERROR",
            message: `${method} ${normalizedPath} failed before receiving a response.`,
          });
        }
        logRequestFailure(logContext, apiError);
        throw apiError;
      }

      const requestId = readRequestId(response.headers);

      if (response.status < 200 || response.status >= 300) {
        const apiError = mapHttpError({
          method,
          path: normalizedPath,
          status: response.status,
          contentType: response.headers.get("content-type"),
          rawBody,
          requestId,
        });
        logRequestFailure(logContext, apiError, response.status);
        throw apiError;
      }

      if (options.expectNoContent) {
        if (response.status !== 204) {
          const apiError = invalidResponseError({
            method,
            path: normalizedPath,
            status: response.status,
            requestId,
            message: "expected HTTP 204 No Content.",
          });
          logRequestFailure(logContext, apiError, response.status);
          throw apiError;
        }
        return undefined;
      }

      if (response.status === 204) {
        const apiError = invalidResponseError({
          method,
          path: normalizedPath,
          status: response.status,
          requestId,
          message: "expected a JSON response body but received HTTP 204.",
        });
        logRequestFailure(logContext, apiError, response.status);
        throw apiError;
      }

      if (!rawBody.trim()) {
        const apiError = invalidResponseError({
          method,
          path: normalizedPath,
          status: response.status,
          requestId,
          message: "response body was empty.",
        });
        logRequestFailure(logContext, apiError, response.status);
        throw apiError;
      }

      let parsedBody: unknown;
      try {
        parsedBody = JSON.parse(rawBody);
      } catch {
        const apiError = invalidResponseError({
          method,
          path: normalizedPath,
          status: response.status,
          requestId,
          message: "response body was not valid JSON.",
        });
        logRequestFailure(logContext, apiError, response.status);
        throw apiError;
      }

      if (!options.schema) {
        throw configurationError("A response schema is required.");
      }

      const parsed = options.schema.safeParse(parsedBody);
      if (!parsed.success) {
        const apiError = invalidResponseError({
          method,
          path: normalizedPath,
          status: response.status,
          requestId,
          issues: normalizeZodIssues(parsed.error.issues),
          message: "response did not match the expected schema.",
        });
        logRequestFailure(logContext, apiError, response.status);
        throw apiError;
      }

      return parsed.data;
    } finally {
      if (timer !== undefined) {
        clearTimeout(timer);
      }
      externalSignal?.removeEventListener("abort", onExternalAbort);
    }
  }

  return {
    async request<T>(options: ApiJsonRequestOptions<T>): Promise<T> {
      const result = await execute({
        ...options,
        expectNoContent: false,
        schema: options.schema,
      });
      return result as T;
    },

    async requestVoid(options: ApiEmptyRequestOptions): Promise<void> {
      await execute({
        ...options,
        expectNoContent: true,
      });
    },
  };
}

let defaultClient: ApiClient | undefined;

export function getApiClient(): ApiClient {
  defaultClient ??= createApiClient();
  return defaultClient;
}
