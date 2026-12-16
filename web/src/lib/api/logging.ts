const REDACTED = "[REDACTED]";
const SENSITIVE_KEY_PATTERN =
  /(pass(?:word)?|secret|token|authorization|cookie|otp|api[-_]?key|session|credential|grant_id)/i;

const MAX_LOG_STRING_LENGTH = 500;
const MAX_LOG_DEPTH = 5;
const MAX_LOG_ARRAY_ITEMS = 20;

export function truncateText(value: string, maxLength: number): string {
  if (value.length <= maxLength) {
    return value;
  }
  return `${value.slice(0, maxLength)}[truncated]`;
}

export function collapseWhitespace(value: string): string {
  return value.replace(/[\u0000-\u001f\u007f]+/g, " ").replace(/\s+/g, " ").trim();
}

export function redactSecrets(value: string): string {
  return value
    .replace(/\bBearer\s+[A-Za-z0-9._~+/=-]+/gi, `Bearer ${REDACTED}`)
    .replace(/\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b/g, REDACTED)
    .replace(/\b(https?:\/\/)([^/\s@]+)@/gi, `$1${REDACTED}@`)
    .replace(
      /((?:["']?)(?:password|confirm_password|refresh_token|access_token|authorization|cookie|set-cookie|otp|secret|api_key|grant_id|token)(?:["']?)\s*[:=]\s*)("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|[^\s,;&}]+)/gi,
      `$1${REDACTED}`,
    );
}

export function sanitizeLogString(value: string): string {
  return truncateText(redactSecrets(value), MAX_LOG_STRING_LENGTH);
}

export function sanitizeForLogging(
  value: unknown,
  depth = 0,
  seen: WeakSet<object> = new WeakSet(),
): unknown {
  if (value === null || value === undefined) {
    return value;
  }

  if (typeof value === "string") {
    return sanitizeLogString(value);
  }

  if (typeof value !== "object") {
    return value;
  }

  if (depth >= MAX_LOG_DEPTH) {
    return "[MAX_DEPTH]";
  }

  if (seen.has(value)) {
    return "[CIRCULAR]";
  }
  seen.add(value);

  if (value instanceof Error) {
    return {
      name: value.name,
      message: sanitizeLogString(value.message),
    };
  }

  if (Array.isArray(value)) {
    return value
      .slice(0, MAX_LOG_ARRAY_ITEMS)
      .map((item) => sanitizeForLogging(item, depth + 1, seen));
  }

  const result: Record<string, unknown> = {};
  for (const [key, item] of Object.entries(value as Record<string, unknown>)) {
    if (SENSITIVE_KEY_PATTERN.test(key)) {
      result[key] = REDACTED;
    } else {
      result[key] = sanitizeForLogging(item, depth + 1, seen);
    }
  }
  return result;
}

export interface ApiLogger {
  warn(message: string, metadata?: Record<string, unknown>): void;
  error(message: string, metadata?: Record<string, unknown>): void;
}

export function createConsoleApiLogger(
  target: Pick<Console, "warn" | "error"> = console,
): ApiLogger {
  return {
    warn(message, metadata) {
      target.warn(`[formyjob-api] ${sanitizeLogString(message)}`, sanitizeForLogging(metadata ?? {}));
    },
    error(message, metadata) {
      target.error(`[formyjob-api] ${sanitizeLogString(message)}`, sanitizeForLogging(metadata ?? {}));
    },
  };
}
