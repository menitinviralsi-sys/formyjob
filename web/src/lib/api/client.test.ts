import { describe, expect, it } from "vitest";
import { z } from "zod";

import { createApiClient } from "./client";
import { ApiError } from "./errors";
import type { ApiLogger } from "./logging";
import type { SyncRevisionConflict } from "./schemas";

const BASE_URL = "https://formyjob-api-staging.onrender.com/api/v1";
const TIMESTAMP = "2026-12-16T02:05:43Z";

interface LogEntry {
  message: string;
  metadata?: Record<string, unknown>;
}

interface FetchCall {
  url: string;
  init: RequestInit;
}

function createTestLogger() {
  const warnings: LogEntry[] = [];
  const errors: LogEntry[] = [];
  const logger: ApiLogger = {
    warn(message, metadata) {
      warnings.push({ message, metadata });
    },
    error(message, metadata) {
      errors.push({ message, metadata });
    },
  };
  return { logger, warnings, errors };
}

function createFetchMock(
  handler: (url: string, init: RequestInit) => Response | Promise<Response>,
) {
  const calls: FetchCall[] = [];
  const fetchImpl = (async (input: RequestInfo | URL, init?: RequestInit) => {
    const requestInit = init ?? {};
    calls.push({ url: String(input), init: requestInit });
    return handler(String(input), requestInit);
  }) as typeof fetch;
  return { fetchImpl, calls };
}

function createHarness(
  handler: (url: string, init: RequestInit) => Response | Promise<Response>,
  options: { baseUrl?: string; timeoutMs?: number } = {},
) {
  const { logger, warnings, errors } = createTestLogger();
  const { fetchImpl, calls } = createFetchMock(handler);
  const client = createApiClient({
    baseUrl: options.baseUrl ?? BASE_URL,
    timeoutMs: options.timeoutMs ?? 5_000,
    fetchImpl,
    logger,
  });
  return { client, calls, logger, warnings, errors };
}

function jsonResponse(
  body: unknown,
  options: { status?: number; headers?: Record<string, string> } = {},
): Response {
  return new Response(JSON.stringify(body), {
    status: options.status ?? 200,
    headers: {
      "content-type": "application/json",
      ...options.headers,
    },
  });
}

function headersOf(call: FetchCall): Record<string, string> {
  return (call.init.headers ?? {}) as Record<string, string>;
}

async function captureApiError(
  promise: Promise<unknown>,
): Promise<ApiError> {
  try {
    await promise;
  } catch (error) {
    expect(error).toBeInstanceOf(ApiError);
    return error as ApiError;
  }
  throw new Error("Expected request to reject with ApiError.");
}

describe("createApiClient", () => {
  it("sends an allowlisted GET request with sorted query and parses JSON", async () => {
    const { client, calls } = createHarness(() =>
      jsonResponse({ status: "alive" }),
    );

    const result = await client.request({
      method: "GET",
      path: "/workspaces",
      query: {
        offset: 0,
        limit: 25,
        status: "ACTIVE",
        empty: undefined,
        absent: null,
      },
      schema: z.object({ status: z.literal("alive") }),
    });

    expect(result).toEqual({ status: "alive" });
    expect(calls).toHaveLength(1);
    expect(calls[0].url).toBe(
      `${BASE_URL}/workspaces?limit=25&offset=0&status=ACTIVE`,
    );
    expect(calls[0].init.method).toBe("GET");
    expect(calls[0].init.body).toBeUndefined();
    expect(calls[0].init.cache).toBe("no-store");
    expect(calls[0].init.redirect).toBe("error");
    expect(calls[0].init.signal).toBeInstanceOf(AbortSignal);
    expect(headersOf(calls[0])).toEqual({
      Accept: "application/json",
    });
  });

  it("sends JSON body, bearer token, and client IP headers without leaking extra headers", async () => {
    const tokenResponse = {
      access_token: "access-token",
      refresh_token: "refresh-token",
      token_type: "bearer",
      expires_in: 900,
    };
    const { client, calls } = createHarness(() => jsonResponse(tokenResponse));

    const result = await client.request({
      method: "POST",
      path: "/auth/login",
      body: { email: "user@example.test", password: "password-value" },
      accessToken: "access-token-value",
      clientIp: "203.0.113.10",
      schema: z.object({
        access_token: z.string(),
        refresh_token: z.string(),
        token_type: z.literal("bearer"),
        expires_in: z.number(),
      }),
      ...({
        headers: {
          Cookie: "bff_session=should-not-forward",
          Origin: "https://evil.example",
          "X-Forwarded-For": "198.51.100.7",
        },
      } as Record<string, unknown>),
    });

    expect(result).toEqual(tokenResponse);
    expect(calls[0].init.method).toBe("POST");
    expect(calls[0].init.body).toBe(
      JSON.stringify({
        email: "user@example.test",
        password: "password-value",
      }),
    );
    expect(headersOf(calls[0])).toEqual({
      Accept: "application/json",
      "Content-Type": "application/json",
      Authorization: "Bearer access-token-value",
      "CF-Connecting-IP": "203.0.113.10",
    });
  });

  it("accepts HTTP 204 for void requests and rejects mismatched 204/200 responses", async () => {
    const responses = [
      new Response(null, { status: 204 }),
      new Response(null, { status: 204 }),
      jsonResponse({ status: "ok" }),
    ];
    const { client, calls } = createHarness(() => {
      const next = responses.shift();
      if (!next) {
        throw new Error("Missing test response.");
      }
      return next;
    });

    await expect(
      client.requestVoid({
        method: "DELETE",
        path: "/workspaces/abc/members/def",
        query: { operation_id: "op-1" },
        accessToken: "access-token-value",
        expectNoContent: true,
      }),
    ).resolves.toBeUndefined();

    const unexpectedJson = await captureApiError(
      client.request({
        method: "GET",
        path: "/health/live",
        schema: z.object({ status: z.literal("alive") }),
      }),
    );
    expect(unexpectedJson.kind).toBe("invalid_response");
    expect(unexpectedJson.code).toBe("API_INVALID_RESPONSE");
    expect(unexpectedJson.status).toBe(204);
    expect(unexpectedJson.message).toContain("received HTTP 204");

    const unexpectedVoid = await captureApiError(
      client.requestVoid({
        method: "POST",
        path: "/auth/logout",
        expectNoContent: true,
      }),
    );
    expect(unexpectedVoid.kind).toBe("invalid_response");
    expect(unexpectedVoid.code).toBe("API_INVALID_RESPONSE");
    expect(unexpectedVoid.status).toBe(200);
    expect(unexpectedVoid.message).toContain("expected HTTP 204");

    expect(calls).toHaveLength(3);
    expect(calls[0].url).toBe(
      `${BASE_URL}/workspaces/abc/members/def?operation_id=op-1`,
    );
    expect(calls[0].init.method).toBe("DELETE");
    expect(headersOf(calls[0]).Authorization).toBe(
      "Bearer access-token-value",
    );
  });

  it("rejects empty, non-JSON, and schema-mismatched success bodies", async () => {
    const responses = [
      new Response("", {
        status: 200,
        headers: { "content-type": "application/json" },
      }),
      new Response("<html>ok</html>", {
        status: 200,
        headers: { "content-type": "text/html" },
      }),
      jsonResponse(
        { status: "wrong" },
        { headers: { "x-request-id": "req-schema-1" } },
      ),
    ];
    const { client, calls } = createHarness(() => {
      const next = responses.shift();
      if (!next) {
        throw new Error("Missing test response.");
      }
      return next;
    });
    const schema = z.object({ status: z.literal("alive") });

    const empty = await captureApiError(
      client.request({ method: "GET", path: "/health/live", schema }),
    );
    expect(empty.kind).toBe("invalid_response");
    expect(empty.message).toContain("response body was empty");

    const nonJson = await captureApiError(
      client.request({ method: "GET", path: "/health/live", schema }),
    );
    expect(nonJson.kind).toBe("invalid_response");
    expect(nonJson.message).toContain("not valid JSON");

    const mismatch = await captureApiError(
      client.request({ method: "GET", path: "/health/live", schema }),
    );
    expect(mismatch.kind).toBe("invalid_response");
    expect(mismatch.code).toBe("API_INVALID_RESPONSE");
    expect(mismatch.status).toBe(200);
    expect(mismatch.requestId).toBe("req-schema-1");
    expect(mismatch.message).toContain("did not match the expected schema");
    expect(mismatch.issues?.[0]?.path).toBe("status");
    expect(calls).toHaveLength(3);
  });

  it("maps FastAPI string, validation, and malformed HTTP error payloads", async () => {
    const responses = [
      jsonResponse(
        { detail: "Authentication required" },
        {
          status: 401,
          headers: { "x-request-id": "req-auth-1" },
        },
      ),
      jsonResponse(
        {
          detail: [
            {
              loc: ["body", "email"],
              msg: "value is not a valid email address",
              type: "value_error",
            },
          ],
        },
        { status: 422, headers: { "cf-ray": "8abc123-DEN" } },
      ),
      new Response("<html>Bad gateway</html>", {
        status: 502,
        headers: { "content-type": "text/html" },
      }),
      new Response("{not-json", {
        status: 500,
        headers: { "content-type": "application/json" },
      }),
      new Response("", { status: 404 }),
      jsonResponse({ unexpected: true }, { status: 400 }),
    ];
    const { client, warnings, errors } = createHarness(() => {
      const next = responses.shift();
      if (!next) {
        throw new Error("Missing test response.");
      }
      return next;
    });
    const schema = z.object({ ok: z.boolean() });

    const unauthorized = await captureApiError(
      client.request({ method: "GET", path: "/workspaces", schema }),
    );
    expect(unauthorized.kind).toBe("http");
    expect(unauthorized.code).toBe("API_HTTP_ERROR");
    expect(unauthorized.status).toBe(401);
    expect(unauthorized.detail).toBe("Authentication required");
    expect(unauthorized.message).toContain("Authentication required");
    expect(unauthorized.requestId).toBe("req-auth-1");

    const validation = await captureApiError(
      client.request({
        method: "POST",
        path: "/auth/login",
        body: { email: "not-an-email" },
        schema,
      }),
    );
    expect(validation.status).toBe(422);
    expect(validation.detail).toBe("Request validation failed.");
    expect(validation.issues).toEqual([
      {
        path: "body.email",
        message: "value is not a valid email address",
        type: "value_error",
      },
    ]);
    expect(validation.requestId).toBe("8abc123-DEN");

    const nonJsonError = await captureApiError(
      client.request({ method: "GET", path: "/health/ready", schema }),
    );
    expect(nonJsonError.status).toBe(502);
    expect(nonJsonError.detail).toBe(
      "Upstream returned a non-JSON error response.",
    );

    const invalidJsonError = await captureApiError(
      client.request({ method: "GET", path: "/health/ready", schema }),
    );
    expect(invalidJsonError.status).toBe(500);
    expect(invalidJsonError.detail).toBe(
      "Upstream returned an invalid JSON error response.",
    );

    const emptyError = await captureApiError(
      client.request({ method: "GET", path: "/health/ready", schema }),
    );
    expect(emptyError.status).toBe(404);
    expect(emptyError.detail).toBeUndefined();
    expect(emptyError.message).toBe(
      "GET /health/ready failed with HTTP 404.",
    );

    const unexpected = await captureApiError(
      client.request({ method: "GET", path: "/health/ready", schema }),
    );
    expect(unexpected.status).toBe(400);
    expect(unexpected.detail).toBe(
      "Upstream returned an unexpected error payload.",
    );

    expect(warnings).toHaveLength(4);
    expect(errors).toHaveLength(2);
    expect(warnings[0].metadata).toMatchObject({
      method: "GET",
      path: "/workspaces",
      status: 401,
      errorKind: "http",
      errorCode: "API_HTTP_ERROR",
      requestId: "req-auth-1",
    });
  });

  it("maps 409 revision conflicts with the structured conflict payload", async () => {
    const conflict: SyncRevisionConflict = {
      error_code: "REVISION_CONFLICT",
      conflict_id: "11111111-1111-4111-8111-111111111111",
      operation_id: "22222222-2222-4222-8222-222222222222",
      entity_type: "matter",
      entity_id: "33333333-3333-4333-8333-333333333333",
      base_revision: 1,
      server_revision: 2,
      conflict_type: "CONCURRENT_UPDATE",
      resolution_status: "PENDING",
      server_entity: { title: "Judul server" },
      local_payload: { title: "Judul lokal" },
      server_updated_at: TIMESTAMP,
    };
    const responses = [
      jsonResponse(conflict, { status: 409 }),
      jsonResponse(
        { error_code: "REVISION_CONFLICT", conflict_id: "invalid" },
        { status: 409 },
      ),
    ];
    const { client } = createHarness(() => {
      const next = responses.shift();
      if (!next) {
        throw new Error("Missing test response.");
      }
      return next;
    });
    const schema = z.object({ ok: z.boolean() });

    const conflictError = await captureApiError(
      client.request({
        method: "PATCH",
        path: "/matters/33333333-3333-4333-8333-333333333333",
        body: { operation_id: conflict.operation_id, base_revision: 1 },
        schema,
      }),
    );
    expect(conflictError.kind).toBe("http");
    expect(conflictError.code).toBe("REVISION_CONFLICT");
    expect(conflictError.status).toBe(409);
    expect(conflictError.isRevisionConflict).toBe(true);
    expect(conflictError.conflict).toEqual(conflict);

    const malformedConflict = await captureApiError(
      client.request({
        method: "PATCH",
        path: "/matters/33333333-3333-4333-8333-333333333333",
        schema,
      }),
    );
    expect(malformedConflict.code).toBe("API_HTTP_ERROR");
    expect(malformedConflict.detail).toBe(
      "Upstream returned an unexpected error payload.",
    );
    expect(malformedConflict.isRevisionConflict).toBe(false);
  });

  it("redacts secrets from error details and logs only safe metadata", async () => {
    const responses = [
      jsonResponse(
        { detail: "Bearer super-secret-token rejected; token=abc123" },
        { status: 401, headers: { "x-request-id": "req-redact-1" } },
      ),
    ];
    const { client, warnings, errors } = createHarness(() => {
      const next = responses.shift();
      if (!next) {
        throw new Error("Missing test response.");
      }
      return next;
    });
    const schema = z.object({ ok: z.boolean() });

    const error = await captureApiError(
      client.request({
        method: "POST",
        path: "/invitations/available",
        query: {
          email: "secret-email@example.test",
          grant_id: "secret-grant-id",
        },
        body: { password: "secret-body-password" },
        accessToken: "super-secret-access-token",
        schema,
      }),
    );

    expect(error.message).not.toContain("super-secret-token");
    expect(error.message).not.toContain("abc123");
    expect(error.message).toContain("[REDACTED]");
    expect(error.detail).not.toContain("super-secret-token");
    expect(error.detail).not.toContain("abc123");

    expect(warnings).toHaveLength(1);
    const serializedLogs = JSON.stringify({ warnings, errors });
    for (const secret of [
      "super-secret-token",
      "abc123",
      "secret-email@example.test",
      "secret-grant-id",
      "secret-body-password",
      "super-secret-access-token",
    ]) {
      expect(serializedLogs).not.toContain(secret);
    }
    expect(warnings[0].metadata).toMatchObject({
      method: "POST",
      path: "/invitations/available",
      status: 401,
      errorKind: "http",
      errorCode: "API_HTTP_ERROR",
      requestId: "req-redact-1",
    });
    expect(JSON.stringify(warnings[0].metadata)).not.toContain("?");
  });

  it("maps timeouts and network failures to normalized errors", async () => {
    const neverResolving = createHarness(
      () => new Promise<Response>(() => {}),
      { timeoutMs: 20 },
    );
    const schema = z.object({ ok: z.boolean() });

    const timeout = await captureApiError(
      neverResolving.client.request({
        method: "GET",
        path: "/health/ready",
        schema,
      }),
    );
    expect(timeout.kind).toBe("timeout");
    expect(timeout.code).toBe("API_TIMEOUT");
    expect(timeout.status).toBeUndefined();
    expect(timeout.message).toContain("timed out after 20 ms");
    expect(neverResolving.errors).toHaveLength(1);
    expect(neverResolving.errors[0].metadata).toMatchObject({
      method: "GET",
      path: "/health/ready",
      errorKind: "timeout",
      errorCode: "API_TIMEOUT",
    });

    const fetcherFails = createHarness(() => {
      throw new TypeError("socket hang up Bearer secret-token-value");
    });
    const network = await captureApiError(
      fetcherFails.client.request({
        method: "GET",
        path: "/health/live",
        schema,
      }),
    );
    expect(network.kind).toBe("network");
    expect(network.code).toBe("API_NETWORK_ERROR");
    expect(network.message).toContain("failed before receiving a response");
    expect(JSON.stringify(fetcherFails.errors)).not.toContain(
      "secret-token-value",
    );
  });

  it("supports per-request timeout overrides and external abort signals", async () => {
    const hanging = createHarness(
      () => new Promise<Response>(() => {}),
      { timeoutMs: 5_000 },
    );
    const schema = z.object({ ok: z.boolean() });

    const overrideTimeout = await captureApiError(
      hanging.client.request({
        method: "GET",
        path: "/health/ready",
        timeoutMs: 15,
        schema,
      }),
    );
    expect(overrideTimeout.code).toBe("API_TIMEOUT");
    expect(overrideTimeout.message).toContain("timed out after 15 ms");

    const preAborted = new AbortController();
    preAborted.abort();
    const notCalled = createHarness(() => jsonResponse({ ok: true }));
    const abortedBefore = await captureApiError(
      notCalled.client.request({
        method: "GET",
        path: "/health/live",
        signal: preAborted.signal,
        schema,
      }),
    );
    expect(abortedBefore.kind).toBe("network");
    expect(abortedBefore.code).toBe("API_REQUEST_ABORTED");
    expect(notCalled.calls).toHaveLength(0);

    const during = createHarness(
      (_url, init) =>
        new Promise<Response>((_resolve, reject) => {
          init.signal?.addEventListener("abort", () => {
            reject(new DOMException("Aborted", "AbortError"));
          });
        }),
    );
    const controller = new AbortController();
    const pending = during.client.request({
      method: "GET",
      path: "/health/ready",
      signal: controller.signal,
      schema,
    });
    controller.abort();
    const abortedDuring = await captureApiError(pending);
    expect(abortedDuring.kind).toBe("network");
    expect(abortedDuring.code).toBe("API_REQUEST_ABORTED");
    expect(during.calls[0].init.signal?.aborted).toBe(true);
    expect(during.errors).toHaveLength(1);
    expect(during.errors[0].metadata).toMatchObject({
      errorKind: "network",
      errorCode: "API_REQUEST_ABORTED",
    });
  });

  it("rejects unsafe configuration before dispatching requests", async () => {
    const { fetchImpl, calls } = createFetchMock(() =>
      jsonResponse({ ok: true }),
    );
    const logger = createTestLogger().logger;

    for (const baseUrl of [
      "",
      "not-a-url",
      "ftp://example.test/api/v1",
      "https://user:secret-pass@example.test/api/v1",
      "https://example.test/api/v1?key=secret-query",
      "https://example.test/api/v1#fragment",
    ]) {
      try {
        createApiClient({ baseUrl, timeoutMs: 5_000, fetchImpl, logger });
        throw new Error(`Expected baseUrl to be rejected: ${baseUrl}`);
      } catch (error) {
        expect(error).toBeInstanceOf(ApiError);
        const apiError = error as ApiError;
        expect(apiError.kind).toBe("configuration");
        expect(apiError.code).toBe("API_CONFIGURATION_ERROR");
        expect(apiError.message).not.toContain("secret-pass");
        expect(apiError.message).not.toContain("secret-query");
      }
    }

    for (const timeoutMs of [0, -1, 1.5, 120_001]) {
      expect(() =>
        createApiClient({
          baseUrl: BASE_URL,
          timeoutMs,
          fetchImpl,
          logger,
        }),
      ).toThrow(/API request timeout/);
    }

    const { client } = createHarness(() => jsonResponse({ ok: true }));
    const schema = z.object({ ok: z.boolean() });

    const invalidPath = await captureApiError(
      client.request({ method: "GET", path: "workspaces", schema }),
    );
    expect(invalidPath.code).toBe("API_CONFIGURATION_ERROR");

    const queryPath = await captureApiError(
      client.request({
        method: "GET",
        path: "/workspaces?limit=1",
        schema,
      }),
    );
    expect(queryPath.code).toBe("API_CONFIGURATION_ERROR");

    const invalidToken = await captureApiError(
      client.request({
        method: "GET",
        path: "/auth/me",
        accessToken: "secret-access-token\nX-Injected: 1",
        schema,
      }),
    );
    expect(invalidToken.code).toBe("API_CONFIGURATION_ERROR");
    expect(invalidToken.message).not.toContain("secret-access-token");

    const invalidClientIp = await captureApiError(
      client.request({
        method: "POST",
        path: "/registration/otp/request",
        clientIp: "203.0.113.10, 198.51.100.7",
        schema,
      }),
    );
    expect(invalidClientIp.code).toBe("API_CONFIGURATION_ERROR");

    const invalidTimeout = await captureApiError(
      client.request({
        method: "GET",
        path: "/health/live",
        timeoutMs: 0,
        schema,
      }),
    );
    expect(invalidTimeout.code).toBe("API_CONFIGURATION_ERROR");

    const circular: Record<string, unknown> = {};
    circular.self = circular;
    const invalidBody = await captureApiError(
      client.request({
        method: "POST",
        path: "/auth/login",
        body: circular,
        schema,
      }),
    );
    expect(invalidBody.code).toBe("API_CONFIGURATION_ERROR");
    expect(calls).toHaveLength(0);
  });
});
