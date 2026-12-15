import "server-only";

import { parseOpaqueSessionId } from "./crypto";

export interface SessionCookieOptions {
  readonly httpOnly: true;
  readonly secure: boolean;
  readonly sameSite: "lax";
  readonly path: "/";
  readonly maxAge: number;
}

export interface SessionCookie {
  readonly name: string;
  readonly value: string;
  readonly options: SessionCookieOptions;
}

export class SessionCookieError extends Error {
  constructor() {
    super("Session cookie value or expiry is invalid.");
    this.name = "SessionCookieError";
  }
}

export function getSessionCookieName(secure: boolean): string {
  return secure ? "__Host-fj_session" : "fj_session";
}

export function createSessionCookie(
  sessionId: string,
  absoluteExpiresAt: Date,
  now: Date = new Date(),
): SessionCookie {
  const secure = process.env.NODE_ENV === "production";
  const expiresAt = absoluteExpiresAt.getTime();
  const currentTime = now.getTime();
  const maxAge = Math.floor((expiresAt - currentTime) / 1000);

  if (
    !parseOpaqueSessionId(sessionId) ||
    !Number.isFinite(expiresAt) ||
    !Number.isFinite(currentTime) ||
    maxAge <= 0
  ) {
    throw new SessionCookieError();
  }

  return {
    name: getSessionCookieName(secure),
    value: sessionId,
    options: {
      httpOnly: true,
      secure,
      sameSite: "lax",
      path: "/",
      maxAge,
    },
  };
}

export function createClearedSessionCookie(): SessionCookie {
  const secure = process.env.NODE_ENV === "production";
  return {
    name: getSessionCookieName(secure),
    value: "",
    options: {
      httpOnly: true,
      secure,
      sameSite: "lax",
      path: "/",
      maxAge: 0,
    },
  };
}
