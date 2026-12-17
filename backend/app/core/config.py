import ipaddress
import logging
import re
import stat
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, ValidationError, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url


logger = logging.getLogger(__name__)

_HTTPS_ORIGIN_PATTERN = re.compile(
    r"^https://"
    r"(?P<host>[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+)"
    r"(?::(?P<port>[0-9]{1,5}))?"
    r"/?$",
    re.IGNORECASE | re.ASCII,
)


def normalize_https_origin(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("HTTPS origin must be a string")
    candidate = value.strip()
    if not candidate:
        raise ValueError("HTTPS origin must not be empty")
    if "?" in candidate or "#" in candidate:
        raise ValueError("HTTPS origin must not contain query or fragment")
    match = _HTTPS_ORIGIN_PATTERN.fullmatch(candidate)
    if match is None:
        raise ValueError("HTTPS origin is invalid")
    host = match.group("host").lower()
    if len(host) > 253:
        raise ValueError("HTTPS origin host is invalid")
    final_label = host.rsplit(".", 1)[-1]
    if not re.search(r"[a-z]", final_label):
        raise ValueError("HTTPS origin host is invalid")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        raise ValueError("HTTPS origin host is invalid")
    port_text = match.group("port")
    if port_text is None:
        return f"https://{host}"
    port = int(port_text)
    if port < 1 or port > 65535:
        raise ValueError("HTTPS origin port is invalid")
    if port == 443:
        return f"https://{host}"
    return f"https://{host}:{port}"


def _log_ca_certificate_diagnostics(ca_certificate: str | None) -> None:
    path = Path(ca_certificate) if ca_certificate else None
    exists = False
    regular_file = False
    readable = False
    size_bytes: int | None = None
    inspection_error: str | None = None

    if path is not None:
        try:
            metadata = path.stat()
        except OSError as exc:
            inspection_error = type(exc).__name__
        else:
            exists = True
            regular_file = stat.S_ISREG(metadata.st_mode)
            if regular_file:
                size_bytes = metadata.st_size
                try:
                    with path.open("rb"):
                        readable = True
                except OSError as exc:
                    inspection_error = type(exc).__name__

    logger.warning(
        "DATABASE_URL CA diagnostic: sslrootcert_found=%s path=%s exists=%s "
        "regular_file=%s readable=%s size_bytes=%s inspection_error=%s",
        path is not None,
        str(path) if path is not None else "<missing>",
        exists,
        regular_file,
        readable,
        size_bytes,
        inspection_error or "none",
    )


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
        hide_input_in_errors=True,
    )

    app_name: str = Field(default="FormyJob API", min_length=1)
    app_env: Literal["development", "test", "staging", "production"] = "development"
    app_host: str = "127.0.0.1"
    app_port: int = Field(default=8000, ge=1, le=65535)
    database_url: str = Field(repr=False)
    database_echo: bool = False
    database_pool_size: int = Field(default=5, ge=1)
    database_max_overflow: int = Field(default=10, ge=0)
    database_pool_timeout: int = Field(default=30, ge=1)
    jwt_secret_key: str = Field(default="", repr=False)
    jwt_issuer: str = "TUNTAS"
    jwt_audience: str = "tuntas-api"
    access_token_ttl_minutes: int = Field(default=15, ge=1, le=1440)
    refresh_token_ttl_days: int = Field(default=30, ge=1, le=365)
    login_max_attempts: int = Field(default=5, ge=1, le=100)
    login_attempt_window_minutes: int = Field(default=15, ge=1, le=1440)
    login_lockout_minutes: int = Field(default=15, ge=1, le=1440)
    registration_otp_digits: int = Field(default=8, ge=6, le=10)
    registration_otp_expiration_seconds: int = Field(default=300, ge=60, le=3600)
    registration_otp_max_attempts: int = Field(default=5, ge=1, le=20)
    registration_otp_resend_cooldown_seconds: int = Field(default=60, ge=10, le=3600)
    invitation_expiration_seconds: int = Field(default=604800, ge=300, le=2592000)
    otp_verifier_pepper: str = Field(default="", repr=False)
    client_ip_source: Literal["direct", "cloudflare"] = "direct"
    client_ip_header: str = "CF-Connecting-IP"
    client_ip_require_header: bool = False
    trusted_proxy_ips: str = Field(default="")
    email_provider: Literal["smtp", "resend", "cloudflare"] = "resend"
    email_from_address: str | None = None
    resend_api_key: str | None = Field(default=None, repr=False)
    cloudflare_api_token: str | None = Field(default=None, repr=False)
    smtp_host: str | None = None
    smtp_port: int = Field(default=587, ge=1, le=65535)
    smtp_username: str | None = None
    smtp_password: str | None = Field(default=None, repr=False)
    smtp_from_email: str | None = None
    smtp_use_tls: bool = True
    frontend_url: str | None = None
    android_release_storage_base_url: str | None = None

    @model_validator(mode="after")
    def validate_staging_secrets(self) -> "Settings":
        if self.app_env in {"staging", "production"}:
            if not self.jwt_secret_key or len(self.jwt_secret_key.strip()) < 32:
                raise ValueError(
                    "JWT_SECRET_KEY must be configured with at least 32 characters"
                )
            if not self.otp_verifier_pepper or len(self.otp_verifier_pepper.strip()) < 32:
                raise ValueError(
                    "OTP_VERIFIER_PEPPER must be configured with at least 32 characters"
                )
            database_url = make_url(self.database_url)
            if database_url.query.get("sslmode") != "verify-full":
                raise ValueError(
                    "DATABASE_URL must use sslmode=verify-full in staging and production"
                )
            ca_certificate = database_url.query.get("sslrootcert")
            _log_ca_certificate_diagnostics(ca_certificate)
            if not ca_certificate or not Path(ca_certificate).is_file():
                raise ValueError(
                    "DATABASE_URL must reference an available PostgreSQL CA certificate"
                )
            if self.client_ip_source != "cloudflare":
                raise ValueError(
                    "CLIENT_IP_SOURCE must be cloudflare in staging and production"
                )
            if not self.client_ip_require_header:
                raise ValueError(
                    "CLIENT_IP_REQUIRE_HEADER must be true in staging and production"
                )
            if self.email_provider == "resend":
                if (
                    not self.resend_api_key
                    or self.resend_api_key != self.resend_api_key.strip()
                    or "\r" in self.resend_api_key
                    or "\n" in self.resend_api_key
                    or not self.email_from_address
                    or not self.email_from_address.strip()
                ):
                    raise ValueError(
                        "RESEND_API_KEY and EMAIL_FROM_ADDRESS are required for Resend"
                    )
            elif self.email_provider == "cloudflare":
                if not self.cloudflare_api_token or not self.email_from_address:
                    raise ValueError(
                        "CLOUDFLARE_API_TOKEN and EMAIL_FROM_ADDRESS are required "
                        "for Cloudflare email"
                    )
            elif (
                not self.smtp_host
                or not self.smtp_username
                or not self.smtp_password
                or not self.smtp_from_email
                or not self.smtp_use_tls
            ):
                raise ValueError(
                    "Authenticated SMTP with TLS is required for staging and production"
                )
        return self

    @field_validator("client_ip_header")
    @classmethod
    def validate_client_ip_header(cls, value: str) -> str:
        if value.strip().lower() != "cf-connecting-ip":
            raise ValueError("CLIENT_IP_HEADER must be CF-Connecting-IP")
        return "CF-Connecting-IP"

    @field_validator("trusted_proxy_ips")
    @classmethod
    def validate_trusted_proxy_ips(cls, value: str) -> str:
        for raw_value in value.split(","):
            candidate = raw_value.strip()
            if not candidate:
                continue
            try:
                ipaddress.ip_network(candidate, strict=False)
            except ValueError as exc:
                raise ValueError(
                    "TRUSTED_PROXY_IPS must contain valid IP networks"
                ) from exc
        return value

    @field_validator("database_url")
    @classmethod
    def validate_postgres_url(cls, value: str) -> str:
        if not value:
            raise ValueError("DATABASE_URL must be configured")
        if not value.startswith("postgresql://") and not value.startswith("postgresql+psycopg://"):
            raise ValueError("DATABASE_URL must use PostgreSQL with the psycopg 3 driver")
        if value.startswith("postgresql://"):
            return value.replace("postgresql://", "postgresql+psycopg://", 1)
        return value

    @field_validator("android_release_storage_base_url")
    @classmethod
    def validate_android_release_storage_base_url(
        cls, value: str | None
    ) -> str | None:
        if value is None or not value.strip():
            return None
        try:
            return normalize_https_origin(value)
        except ValueError as exc:
            raise ValueError(
                "ANDROID_RELEASE_STORAGE_BASE_URL must be a valid HTTPS origin"
            ) from exc

    @property
    def safe_database_url(self) -> str:
        url = make_url(self.database_url)
        if url.password is None:
            return str(url)
        return url.set(password="****").render_as_string(hide_password=False)


@lru_cache
def get_settings() -> Settings:
    try:
        return Settings()
    except ValidationError as exc:
        raise RuntimeError("Invalid backend configuration") from exc
