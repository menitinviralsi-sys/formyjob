from __future__ import annotations

from collections.abc import Mapping
from typing import Any
from urllib.parse import urlsplit

from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.core.config import normalize_https_origin
from app.repositories.android_releases import get_latest_active_android_release
from app.schemas.app_releases import (
    ANDROID_RELEASE_FILE_PATH_PATTERN,
    ANDROID_RELEASE_PUBLIC_PATH_PREFIX,
    AndroidReleaseResponse,
)


class AndroidReleaseNotFoundError(Exception):
    pass


class AndroidReleaseUnavailableError(Exception):
    pass


def build_android_release_download_url(storage_base_url: str, file_path: str) -> str:
    try:
        origin = normalize_https_origin(storage_base_url)
    except (TypeError, ValueError) as exc:
        raise ValueError("Invalid Android release storage base URL") from exc
    if not isinstance(file_path, str) or not ANDROID_RELEASE_FILE_PATH_PATTERN.fullmatch(
        file_path
    ):
        raise ValueError("Invalid Android release file path")
    if (
        any(segment in {".", ".."} for segment in file_path.split("/"))
        or "%" in file_path
        or "\\" in file_path
    ):
        raise ValueError("Invalid Android release file path")

    download_url = f"{origin}{ANDROID_RELEASE_PUBLIC_PATH_PREFIX}{file_path}"
    parsed_origin = urlsplit(origin)
    parsed_url = urlsplit(download_url)
    if (
        parsed_url.scheme != "https"
        or parsed_url.netloc != parsed_origin.netloc
        or parsed_url.path != f"{ANDROID_RELEASE_PUBLIC_PATH_PREFIX}{file_path}"
        or parsed_url.query
        or parsed_url.fragment
        or parsed_url.username is not None
        or parsed_url.password is not None
    ):
        raise ValueError("Invalid Android release download URL")
    return download_url


def get_latest_android_release(
    *,
    db: Session,
    storage_base_url: str | None,
) -> AndroidReleaseResponse:
    if not isinstance(storage_base_url, str) or not storage_base_url.strip():
        raise AndroidReleaseUnavailableError("Android release storage is not configured")
    try:
        normalize_https_origin(storage_base_url)
    except ValueError as exc:
        raise AndroidReleaseUnavailableError("Invalid Android release storage base URL") from exc

    row = get_latest_active_android_release(db)
    if row is None:
        raise AndroidReleaseNotFoundError("No active Android release found")
    if not isinstance(row, Mapping):
        raise AndroidReleaseUnavailableError("Invalid Android release metadata")

    try:
        file_path = row["file_path"]
        download_url = build_android_release_download_url(storage_base_url, file_path)
        return AndroidReleaseResponse(
            platform=row["platform"],
            version_code=row["version_code"],
            version_name=row["version_name"],
            file_path=file_path,
            file_size=row["file_size"],
            sha256=row["sha256"],
            min_sdk=row["min_sdk"],
            minimum_supported_version_code=None,
            release_notes=row.get("release_notes"),
            published_at=row["published_at"],
            download_url=download_url,
        )
    except (KeyError, TypeError, ValueError, ValidationError) as exc:
        raise AndroidReleaseUnavailableError("Invalid Android release metadata") from exc
