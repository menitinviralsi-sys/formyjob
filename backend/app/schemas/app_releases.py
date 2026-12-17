from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core.config import normalize_https_origin

ANDROID_RELEASE_FILE_PATH_PATTERN = re.compile(
    r"^releases/[A-Za-z0-9][A-Za-z0-9._-]{0,63}/"
    r"[A-Za-z0-9][A-Za-z0-9._-]{0,120}\.apk$"
)
ANDROID_RELEASE_PUBLIC_PATH_PREFIX = "/storage/v1/object/public/android-releases/"
_SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")
_MAX_FILE_SIZE_BYTES = 1_073_741_824


class AndroidReleaseResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")

    platform: Literal["android"]
    version_code: int = Field(ge=1, le=2_147_483_647)
    version_name: str = Field(min_length=1, max_length=64)
    file_path: str = Field(max_length=256)
    file_size: int = Field(ge=1, le=_MAX_FILE_SIZE_BYTES)
    sha256: str
    min_sdk: int = Field(ge=1, le=100)
    minimum_supported_version_code: int | None = Field(
        default=None,
        ge=1,
        le=2_147_483_647,
    )
    release_notes: str | None = Field(default=None, max_length=5000)
    published_at: datetime
    download_url: str = Field(max_length=2048)

    @field_validator("version_name")
    @classmethod
    def validate_version_name(cls, value: str) -> str:
        if value != value.strip():
            raise ValueError("version_name must not have surrounding whitespace")
        return value

    @field_validator("file_path")
    @classmethod
    def validate_file_path(cls, value: str) -> str:
        if not ANDROID_RELEASE_FILE_PATH_PATTERN.fullmatch(value):
            raise ValueError("file_path must match the Android release APK path pattern")
        if (
            any(segment in {".", ".."} for segment in value.split("/"))
            or "%" in value
            or "\\" in value
        ):
            raise ValueError("file_path contains an unsafe path segment")
        return value

    @field_validator("sha256")
    @classmethod
    def validate_sha256(cls, value: str) -> str:
        if not _SHA256_PATTERN.fullmatch(value):
            raise ValueError("sha256 must be 64 lowercase hexadecimal characters")
        return value

    @field_validator("published_at")
    @classmethod
    def validate_published_at(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("published_at must include timezone information")
        return value.astimezone(timezone.utc)

    @field_validator("download_url")
    @classmethod
    def validate_download_url(cls, value: str) -> str:
        if value != value.strip() or any(character.isspace() for character in value):
            raise ValueError("download_url must not contain whitespace")
        if any(marker in value for marker in ("?", "#", "\\")):
            raise ValueError("download_url must not contain query, fragment, or backslash")
        parsed = urlsplit(value)
        if parsed.scheme != "https" or not parsed.hostname:
            raise ValueError("download_url must use HTTPS")
        if parsed.username is not None or parsed.password is not None:
            raise ValueError("download_url must not contain credentials")
        if parsed.query or parsed.fragment:
            raise ValueError("download_url must not contain query or fragment")
        try:
            parsed.port
            normalize_https_origin(f"https://{parsed.netloc}")
        except ValueError as exc:
            raise ValueError("download_url host is invalid") from exc
        if not parsed.path.startswith(ANDROID_RELEASE_PUBLIC_PATH_PREFIX):
            raise ValueError("download_url path is invalid")
        return value

    @model_validator(mode="after")
    def validate_release_consistency(self) -> AndroidReleaseResponse:
        if (
            self.minimum_supported_version_code is not None
            and self.minimum_supported_version_code > self.version_code
        ):
            raise ValueError(
                "minimum_supported_version_code must not exceed version_code"
            )
        expected_path = f"{ANDROID_RELEASE_PUBLIC_PATH_PREFIX}{self.file_path}"
        if urlsplit(self.download_url).path != expected_path:
            raise ValueError("download_url path does not match file_path")
        return self
