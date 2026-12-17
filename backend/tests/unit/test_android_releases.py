from __future__ import annotations

import re
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy.exc import OperationalError

from app.core.config import Settings, get_settings, normalize_https_origin
from app.db.session import get_db
from app.main import app
from app.schemas.app_releases import AndroidReleaseResponse
from app.services.android_releases import build_android_release_download_url

BASE_URL = "https://project.supabase.co"
ENDPOINT = "/api/v1/app-releases/android/latest"
VALID_SHA256 = "a" * 64
VALID_FILE_PATH = "releases/1.0.1/FormyJob.apk"
EXPECTED_DOWNLOAD_URL = (
    f"{BASE_URL}/storage/v1/object/public/android-releases/{VALID_FILE_PATH}"
)


@pytest.fixture(autouse=True)
def clear_dependency_overrides():
    yield
    app.dependency_overrides.clear()


class _FakeMappings:
    def __init__(self, row):
        self._row = row

    def first(self):
        return self._row


class _FakeResult:
    def __init__(self, row):
        self._row = row

    def mappings(self):
        return _FakeMappings(self._row)


class FakeSession:
    def __init__(self, *, row=None, error=None):
        self.row = row
        self.error = error
        self.calls = []
        self.rolled_back = False

    def execute(self, statement, params=None):
        self.calls.append((statement, params))
        if self.error is not None:
            raise self.error
        return _FakeResult(self.row)

    def commit(self):
        return None

    def rollback(self):
        self.rolled_back = True


def _valid_row(**overrides):
    row = {
        "platform": "android",
        "version_code": 2,
        "version_name": "1.0.1",
        "file_path": VALID_FILE_PATH,
        "file_size": 12_345_678,
        "sha256": VALID_SHA256,
        "min_sdk": 24,
        "release_notes": "Catatan rilis.",
        "published_at": datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc),
        # Extra columns that must not leak into the response.
        "id": "11111111-1111-1111-1111-111111111111",
        "is_active": True,
        "created_at": datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc),
    }
    row.update(overrides)
    return row


def _settings(storage_base_url: str | None = BASE_URL) -> Settings:
    return Settings(
        _env_file=None,
        database_url="postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
        app_env="test",
        android_release_storage_base_url=storage_base_url,
    )


def _client(
    session: FakeSession,
    settings=None,
    *,
    raise_server_exceptions: bool = True,
) -> TestClient:
    def override_db():
        yield session

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_settings] = lambda: (
        settings if settings is not None else _settings()
    )
    return TestClient(app, raise_server_exceptions=raise_server_exceptions)


def test_latest_android_release_returns_validated_response_without_auth():
    session = FakeSession(row=_valid_row())
    response = _client(session).get(ENDPOINT)

    assert response.status_code == 200
    assert "www-authenticate" not in response.headers
    data = response.json()
    assert set(data) == {
        "platform",
        "version_code",
        "version_name",
        "file_path",
        "file_size",
        "sha256",
        "min_sdk",
        "minimum_supported_version_code",
        "release_notes",
        "published_at",
        "download_url",
    }
    assert data["platform"] == "android"
    assert data["version_code"] == 2
    assert data["version_name"] == "1.0.1"
    assert data["file_path"] == VALID_FILE_PATH
    assert data["file_size"] == 12_345_678
    assert data["sha256"] == VALID_SHA256
    assert data["min_sdk"] == 24
    assert data["minimum_supported_version_code"] is None
    assert data["release_notes"] == "Catatan rilis."
    assert datetime.fromisoformat(
        data["published_at"].replace("Z", "+00:00")
    ) == datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)
    assert data["download_url"] == EXPECTED_DOWNLOAD_URL
    assert "id" not in data
    assert "created_at" not in data
    assert len(session.calls) == 1


def test_nullable_release_notes_is_preserved():
    session = FakeSession(row=_valid_row(release_notes=None))
    response = _client(session).get(ENDPOINT)

    assert response.status_code == 200
    assert response.json()["release_notes"] is None


def test_query_only_selects_active_published_android_release_without_writes():
    session = FakeSession(row=_valid_row())
    response = _client(session).get(ENDPOINT)

    assert response.status_code == 200
    statement, params = session.calls[0]
    sql = str(statement)
    assert sql.lstrip().upper().startswith("SELECT")
    assert "FROM public.app_releases" in sql
    assert "platform = :platform" in sql
    assert "is_active = true" in sql
    assert "published_at <= now()" in sql
    assert "ORDER BY published_at DESC, created_at DESC, version_code DESC" in sql
    assert "LIMIT 1" in sql
    assert params == {"platform": "android"}
    assert "minimum_supported_version_code" not in sql
    assert re.search(r"\b(INSERT|UPDATE|DELETE|ALTER|DROP|TRUNCATE)\b", sql, re.IGNORECASE) is None


def test_missing_active_release_returns_404_with_generic_message():
    session = FakeSession(row=None)
    response = _client(session).get(ENDPOINT)

    assert response.status_code == 404
    assert response.json() == {"detail": "Android release not found"}


def test_database_failure_returns_503_without_leaking_details():
    session = FakeSession(
        error=OperationalError(
            "SELECT latest release",
            {},
            RuntimeError("connection refused: internal-db-detail"),
        )
    )
    response = _client(session).get(ENDPOINT)

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Android release metadata is unavailable"
    }
    assert "internal-db-detail" not in response.text
    assert session.rolled_back is True


def test_unexpected_programming_error_is_not_converted_to_503():
    session = FakeSession(error=RuntimeError("unexpected programming error: internal-detail"))
    response = _client(session, raise_server_exceptions=False).get(ENDPOINT)

    assert response.status_code == 500
    assert response.status_code != 503
    assert "Android release metadata is unavailable" not in response.text
    assert "unexpected programming error: internal-detail" not in response.text
    assert session.rolled_back is False


@pytest.mark.parametrize(
    "overrides",
    [
        {"sha256": "A" * 64},
        {"sha256": "a" * 63},
        {"sha256": "g" * 64},
        {"sha256": ""},
        {"file_size": 0},
        {"file_size": -1},
        {"file_size": 1_073_741_825},
        {"file_path": "releases/1.0.1/../FormyJob.apk"},
        {"file_path": "releases/../1.0.1/FormyJob.apk"},
        {"file_path": "releases/1.0.1/%2e%2e/FormyJob.apk"},
        {"file_path": "releases/1.0.1/FormyJob.apk?download=1"},
        {"file_path": "releases/1.0.1/FormyJob.apk#fragment"},
        {"file_path": "/releases/1.0.1/FormyJob.apk"},
        {"file_path": "releases//FormyJob.apk"},
        {"file_path": "releases/1.0.1/FormyJob.exe"},
        {"file_path": "releases/1.0.1/sub/FormyJob.apk"},
        {"file_path": "releases\\1.0.1\\FormyJob.apk"},
        {"version_code": 0},
        {"version_name": " 1.0.1"},
        {"min_sdk": 0},
        {"min_sdk": 101},
        {"platform": "ios"},
        {"published_at": datetime(2026, 12, 16, 12, 0)},
    ],
)
def test_invalid_release_metadata_is_rejected_without_download_url(overrides):
    session = FakeSession(row=_valid_row(**overrides))
    response = _client(session).get(ENDPOINT)

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Android release metadata is unavailable"
    }
    assert "download_url" not in response.text


def test_missing_storage_base_url_returns_503_without_querying_database():
    session = FakeSession(row=_valid_row())
    response = _client(session, settings=_settings(None)).get(ENDPOINT)

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Android release metadata is unavailable"
    }
    assert session.calls == []


def test_invalid_storage_base_url_is_rejected_by_service():
    session = FakeSession(row=_valid_row())
    settings = SimpleNamespace(
        android_release_storage_base_url="http://project.supabase.co"
    )
    response = _client(session, settings=settings).get(ENDPOINT)

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Android release metadata is unavailable"
    }
    assert session.calls == []


@pytest.mark.parametrize(
    ("raw_origin", "expected"),
    [
        ("https://project.supabase.co", BASE_URL),
        ("https://project.supabase.co/", BASE_URL),
        ("https://PROJECT.SUPABASE.CO", BASE_URL),
        ("https://project.supabase.co:443", BASE_URL),
        ("https://project.supabase.co:8443", "https://project.supabase.co:8443"),
    ],
)
def test_valid_https_origin_is_normalized(raw_origin, expected):
    assert normalize_https_origin(raw_origin) == expected


@pytest.mark.parametrize(
    "invalid_origin",
    [
        "http://project.supabase.co",
        "https://user@project.supabase.co",
        "https://user:pass@project.supabase.co",
        "https://project.supabase.co?x=1",
        "https://project.supabase.co/?x=1",
        "https://project.supabase.co#fragment",
        "https://project.supabase.co/storage/v1",
        "https://",
        "https://*.supabase.co",
        "https://bad_host.supabase.co",
        "https://-bad.supabase.co",
        "https://bad-.supabase.co",
        "https://project..supabase.co",
        "https://project.supabase.co:0",
        "https://project.supabase.co:70000",
        "https://127.0.0.1",
        "ftp://project.supabase.co",
        "https://project supabase.co",
        "https://ſ.supabase.co",
        "https://examplKe.supabase.co",
    ],
)
def test_invalid_https_origin_is_rejected(invalid_origin):
    with pytest.raises(ValueError):
        normalize_https_origin(invalid_origin)


@pytest.mark.parametrize(
    "invalid_origin",
    [
        "http://project.supabase.co",
        "https://user@project.supabase.co",
        "https://project.supabase.co/path",
        "https://project.supabase.co?x=1",
        "https://project.supabase.co#fragment",
        "https://ſ.supabase.co",
        "https://examplKe.supabase.co",
    ],
)
def test_settings_rejects_invalid_android_release_storage_base_url(invalid_origin):
    with pytest.raises(ValidationError, match="ANDROID_RELEASE_STORAGE_BASE_URL"):
        Settings(
            _env_file=None,
            database_url="postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
            app_env="test",
            android_release_storage_base_url=invalid_origin,
        )


def test_settings_reads_android_release_storage_base_url_from_environment(
    monkeypatch,
):
    monkeypatch.setenv(
        "ANDROID_RELEASE_STORAGE_BASE_URL",
        "https://env-project.supabase.co/",
    )
    settings = Settings(
        _env_file=None,
        database_url="postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
        app_env="test",
    )

    assert (
        settings.android_release_storage_base_url
        == "https://env-project.supabase.co"
    )


def test_download_url_is_built_with_https_public_storage_path():
    assert (
        build_android_release_download_url(BASE_URL + "/", VALID_FILE_PATH)
        == EXPECTED_DOWNLOAD_URL
    )


@pytest.mark.parametrize(
    "file_path",
    [
        "releases/1.0.1/../FormyJob.apk",
        "releases/1.0.1/%2e%2e/FormyJob.apk",
        "releases/1.0.1/FormyJob.apk?x=1",
        "releases/1.0.1/FormyJob.apk#fragment",
        "/releases/1.0.1/FormyJob.apk",
        "releases//FormyJob.apk",
        "releases\\1.0.1\\FormyJob.apk",
        "releases/1.0.1/FormyJob.exe",
        "releases/1.0.1/sub/FormyJob.apk",
        "releases/./FormyJob.apk",
    ],
)
def test_build_download_url_rejects_invalid_file_path(file_path):
    with pytest.raises(ValueError):
        build_android_release_download_url(BASE_URL, file_path)


@pytest.mark.parametrize("base_url", ["http://project.supabase.co", "https://"])
def test_build_download_url_rejects_invalid_base_url(base_url):
    with pytest.raises(ValueError):
        build_android_release_download_url(base_url, VALID_FILE_PATH)


@pytest.mark.parametrize(
    "download_url",
    [
        "http://project.supabase.co/storage/v1/object/public/android-releases/releases/1.0.1/FormyJob.apk",
        EXPECTED_DOWNLOAD_URL + "?download=1",
        EXPECTED_DOWNLOAD_URL + "#fragment",
        f"{BASE_URL}/storage/v1/object/public/android-releases/releases/1.0.1/Other.apk",
        "https://user@project.supabase.co/storage/v1/object/public/android-releases/releases/1.0.1/FormyJob.apk",
        "https://bad_host.supabase.co/storage/v1/object/public/android-releases/releases/1.0.1/FormyJob.apk",
    ],
)
def test_response_schema_rejects_untrusted_download_url(download_url):
    with pytest.raises(ValidationError):
        AndroidReleaseResponse(
            platform="android",
            version_code=2,
            version_name="1.0.1",
            file_path=VALID_FILE_PATH,
            file_size=12_345_678,
            sha256=VALID_SHA256,
            min_sdk=24,
            minimum_supported_version_code=None,
            release_notes="Catatan rilis.",
            published_at=datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc),
            download_url=download_url,
        )


def test_existing_endpoints_are_unchanged():
    paths = app.openapi()["paths"]
    assert ENDPOINT in paths
    assert "/api/v1/health/live" in paths
    assert "/api/v1/auth/login" in paths
    assert "/api/v1/workspaces" in paths
    assert "security" not in paths[ENDPOINT]["get"]

    session = FakeSession(row=None)
    client = _client(session)
    live = client.get("/api/v1/health/live")
    assert live.status_code == 200
    assert live.json() == {"status": "alive"}

    me = client.get("/api/v1/auth/me")
    assert me.status_code == 401
    assert me.json() == {"detail": "Authentication required"}
