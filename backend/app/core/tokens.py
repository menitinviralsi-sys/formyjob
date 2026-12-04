from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import jwt

from app.core.config import Settings


class InvalidAccessToken(ValueError):
    pass


def create_access_token(
    settings: Settings,
    *,
    user_id: UUID,
    email: str,
    global_role: str,
) -> tuple[str, int]:
    if not settings.jwt_secret_key:
        raise RuntimeError("JWT_SECRET_KEY is not configured")
    now = datetime.now(timezone.utc)
    expires = now + timedelta(minutes=settings.access_token_ttl_minutes)
    payload = {
        "sub": str(user_id),
        "email": email,
        "global_role": global_role,
        "type": "access",
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "iat": now,
        "exp": expires,
        "jti": str(uuid4()),
    }
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm="HS256")
    return token, settings.access_token_ttl_minutes * 60


def verify_access_token(settings: Settings, token: str) -> dict[str, object]:
    if not settings.jwt_secret_key:
        raise RuntimeError("JWT_SECRET_KEY is not configured")
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=["HS256"],
            issuer=settings.jwt_issuer,
            audience=settings.jwt_audience,
            options={"require": ["sub", "exp", "iat", "iss", "aud", "type"]},
        )
    except jwt.PyJWTError as exc:
        raise InvalidAccessToken("Invalid access token") from exc
    if payload.get("type") != "access":
        raise InvalidAccessToken("Invalid access token")
    try:
        UUID(str(payload["sub"]))
    except (KeyError, ValueError):
        raise InvalidAccessToken("Invalid access token")
    return payload
