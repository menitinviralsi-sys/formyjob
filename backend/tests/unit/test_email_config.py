from sqlalchemy.engine import make_url

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def _set_staging_resend_environment(monkeypatch, tmp_path):
    ca_certificate = tmp_path / "supabase-ca.crt"
    ca_certificate.write_text("test-only-certificate", encoding="utf-8")
    database_url = make_url(
        "postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas"
    ).set(
        query={
            "sslmode": "verify-full",
            "sslrootcert": str(ca_certificate),
        }
    )
    monkeypatch.setenv(
        "DATABASE_URL",
        database_url.render_as_string(hide_password=False),
    )
    monkeypatch.setenv("APP_ENV", "staging")
    monkeypatch.setenv("JWT_SECRET_KEY", "j" * 32)
    monkeypatch.setenv("OTP_VERIFIER_PEPPER", "p" * 32)
    monkeypatch.setenv("EMAIL_PROVIDER", "resend")
    monkeypatch.setenv("RESEND_API_KEY", "re_test-only-key")
    monkeypatch.setenv("EMAIL_FROM_ADDRESS", "FormyJob <no-reply@formyjob.my.id>")
    monkeypatch.delenv("CLOUDFLARE_API_TOKEN", raising=False)
    monkeypatch.setenv("CLIENT_IP_SOURCE", "cloudflare")
    monkeypatch.setenv("CLIENT_IP_REQUIRE_HEADER", "true")


def test_staging_resend_requires_no_cloudflare_token(monkeypatch, tmp_path):
    _set_staging_resend_environment(monkeypatch, tmp_path)

    settings = Settings()

    assert settings.email_provider == "resend"
    assert settings.resend_api_key == "re_test-only-key"


def test_staging_resend_requires_resend_api_key(monkeypatch, tmp_path):
    _set_staging_resend_environment(monkeypatch, tmp_path)
    monkeypatch.delenv("RESEND_API_KEY", raising=False)

    with pytest.raises(ValidationError, match="RESEND_API_KEY"):
        Settings()


def test_settings_repr_hides_resend_api_key():
    settings = Settings(
        database_url="postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
        app_env="test",
        resend_api_key="re_test-sensitive-value",
    )

    assert "re_test-sensitive-value" not in repr(settings)


def test_resend_is_the_default_email_provider():
    settings = Settings(
        database_url="postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
        app_env="test",
    )

    assert settings.email_provider == "resend"


def test_settings_rejects_unknown_email_provider():
    with pytest.raises(ValidationError, match="email_provider"):
        Settings(
            database_url="postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
            app_env="test",
            email_provider="invalid",
        )
