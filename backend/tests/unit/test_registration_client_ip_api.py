import pytest
from fastapi.testclient import TestClient

from app.api import account_registration as account_registration_api
from app.core.config import Settings, get_settings
from app.main import app
from app.services.account_registration import OtpAttemptLimit


@pytest.fixture(autouse=True)
def clear_dependency_overrides():
    yield
    app.dependency_overrides.clear()


def _cloudflare_settings() -> Settings:
    return Settings(
        database_url="postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
        app_env="test",
        client_ip_source="cloudflare",
        client_ip_require_header=True,
    )


def test_registration_otp_request_rejects_x_forwarded_for_only():
    app.dependency_overrides[get_settings] = _cloudflare_settings
    client = TestClient(app)

    response = client.post(
        "/api/v1/registration/otp/request",
        json={"email": "client-ip-test@example.test"},
        headers={"X-Forwarded-For": "198.51.100.20, 10.0.0.1"},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "Client identity could not be verified"}


def test_registration_otp_request_rejects_malformed_cloudflare_header():
    app.dependency_overrides[get_settings] = _cloudflare_settings
    client = TestClient(app)

    response = client.post(
        "/api/v1/registration/otp/request",
        json={"email": "client-ip-test@example.test"},
        headers={"CF-Connecting-IP": "198.51.100.20, 10.0.0.1"},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "Client identity could not be verified"}


def test_registration_otp_request_returns_503_when_email_provider_is_unconfigured():
    settings = Settings(
        database_url="postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
        app_env="test",
        client_ip_source="cloudflare",
        client_ip_require_header=True,
        email_provider="cloudflare",
        email_from_address="FormyJob <no-reply@example.test>",
    )
    app.dependency_overrides[get_settings] = lambda: settings
    client = TestClient(app)

    response = client.post(
        "/api/v1/registration/otp/request",
        json={"email": "client-ip-test@example.com"},
        headers={"CF-Connecting-IP": "198.51.100.20"},
    )

    assert response.status_code == 503
    assert response.json() == {"detail": "Email service is unavailable"}


def test_registration_otp_request_returns_429_when_rate_limited(monkeypatch):
    settings = Settings(
        database_url="postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
        app_env="test",
        client_ip_source="cloudflare",
        client_ip_require_header=True,
    )
    app.dependency_overrides[get_settings] = lambda: settings
    monkeypatch.setattr(account_registration_api, "_sender", lambda _: object())

    def raise_attempt_limit(*args, **kwargs):
        raise OtpAttemptLimit("Rate limit has been reached")

    monkeypatch.setattr(
        account_registration_api,
        "request_registration_otp",
        raise_attempt_limit,
    )
    client = TestClient(app)

    response = client.post(
        "/api/v1/registration/otp/request",
        json={"email": "rate-limit-test@example.com"},
        headers={"CF-Connecting-IP": "198.51.100.21"},
    )

    assert response.status_code == 429
    assert response.json() == {
        "detail": "Please wait before requesting another code"
    }
