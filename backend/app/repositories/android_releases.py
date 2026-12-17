from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session

LATEST_ACTIVE_ANDROID_RELEASE_SQL = """
SELECT
    platform,
    version_code,
    version_name,
    file_path,
    file_size,
    sha256,
    min_sdk,
    release_notes,
    published_at
FROM public.app_releases
WHERE platform = :platform
  AND is_active = true
  AND published_at <= now()
ORDER BY published_at DESC, created_at DESC, version_code DESC
LIMIT 1
"""

_LATEST_ACTIVE_ANDROID_RELEASE_QUERY = text(LATEST_ACTIVE_ANDROID_RELEASE_SQL)


def get_latest_active_android_release(
    session: Session,
) -> Mapping[str, Any] | None:
    result = session.execute(
        _LATEST_ACTIVE_ANDROID_RELEASE_QUERY,
        {"platform": "android"},
    )
    row = result.mappings().first()
    return dict(row) if row is not None else None
