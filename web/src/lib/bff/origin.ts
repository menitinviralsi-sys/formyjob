import "server-only";

export class OriginValidationError extends Error {
  readonly statusCode = 403;

  constructor() {
    super("Request origin was rejected.");
    this.name = "OriginValidationError";
  }
}

const MUTATING_METHODS = new Set(["POST", "PUT", "PATCH", "DELETE"]);

export function assertSameOrigin(
  request: Pick<Request, "headers" | "method">,
  expectedOrigin: string,
): void {
  const origin = request.headers.get("origin");
  const method = request.method.toUpperCase();

  if (
    !MUTATING_METHODS.has(method) ||
    !origin ||
    origin === "null" ||
    origin !== expectedOrigin
  ) {
    throw new OriginValidationError();
  }

  const fetchSite = request.headers.get("sec-fetch-site");
  if (fetchSite !== null && fetchSite !== "same-origin") {
    throw new OriginValidationError();
  }
}
