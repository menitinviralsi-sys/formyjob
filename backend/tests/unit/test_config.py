import logging

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_database_url_accepts_psycopg_postgres(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
    )
    settings = Settings()
    assert settings.database_url.startswith("postgresql+psycopg://")


def test_database_url_normalizes_postgres_scheme(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://tuntas:test@127.0.0.1:5432/tuntas",
    )
    settings = Settings()
    assert settings.database_url.startswith("postgresql+psycopg://")


def test_database_url_rejects_sqlite(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///test.db")
    with pytest.raises(ValidationError):
        Settings()


def test_missing_database_url(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(ValidationError):
        Settings()


def test_safe_database_url_does_not_expose_password(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://tuntas:secret-value@127.0.0.1:5432/tuntas",
    )
    settings = Settings()
    assert "secret-value" not in settings.safe_database_url


def test_settings_repr_hides_database_and_email_credentials():
    settings = Settings(
        database_url="postgresql+psycopg://tuntas:db-secret@127.0.0.1:5432/tuntas",
        app_env="test",
        cloudflare_api_token="cloudflare-secret",
    )

    assert "db-secret" not in repr(settings)
    assert "cloudflare-secret" not in repr(settings)


def test_settings_reads_optional_frontend_url():
    settings = Settings(
        database_url="postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
        app_env="test",
        frontend_url="https://app.formyjob.my.id",
    )

    assert settings.frontend_url == "https://app.formyjob.my.id"


@pytest.mark.parametrize("app_env", ["staging", "production"])
def test_deployment_environments_reject_missing_jwt_secret(monkeypatch, app_env):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
    )
    monkeypatch.setenv("APP_ENV", app_env)
    monkeypatch.delenv("OTP_VERIFIER_PEPPER", raising=False)
    monkeypatch.delenv("JWT_SECRET_KEY", raising=False)
    with pytest.raises(ValidationError):
        Settings()


@pytest.mark.parametrize("app_env", ["staging", "production"])
def test_deployment_environments_reject_missing_otp_pepper(monkeypatch, app_env):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
    )
    monkeypatch.setenv("APP_ENV", app_env)
    monkeypatch.setenv("JWT_SECRET_KEY", "j" * 32)
    monkeypatch.delenv("OTP_VERIFIER_PEPPER", raising=False)
    with pytest.raises(ValidationError) as error:
        Settings()
    assert "OTP_VERIFIER_PEPPER" in str(error.value)


def test_staging_rejects_short_jwt_secret_without_echoing_value(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
    )
    monkeypatch.setenv("APP_ENV", "staging")
    monkeypatch.setenv("JWT_SECRET_KEY", "short-secret-value")
    monkeypatch.setenv("OTP_VERIFIER_PEPPER", "p" * 32)
    with pytest.raises(ValidationError) as error:
        Settings()
    assert "JWT_SECRET_KEY" in str(error.value)
    assert "short-secret-value" not in str(error.value)


def test_staging_accepts_verified_tls_and_cloudflare_configuration(
    monkeypatch, tmp_path, caplog
):
    from sqlalchemy.engine import make_url

    from app.db.session import create_database_engine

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
    monkeypatch.setenv("EMAIL_PROVIDER", "cloudflare")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "test-only-cloudflare-token")
    monkeypatch.setenv("EMAIL_FROM_ADDRESS", "FormyJob <no-reply@example.test>")
    monkeypatch.setenv("CLIENT_IP_SOURCE", "cloudflare")
    monkeypatch.setenv("CLIENT_IP_REQUIRE_HEADER", "true")
    monkeypatch.setenv("DATABASE_ECHO", "true")
    with caplog.at_level(logging.WARNING, logger="app.core.config"):
        settings = Settings()
    engine = create_database_engine(settings)
    try:
        assert settings.app_env == "staging"
        assert engine.echo is False
    finally:
        engine.dispose()
    assert "sslrootcert_found=True" in caplog.text
    assert f"path={ca_certificate}" in caplog.text
    assert "exists=True" in caplog.text
    assert "regular_file=True" in caplog.text
    assert "readable=True" in caplog.text
    assert f"size_bytes={ca_certificate.stat().st_size}" in caplog.text
    assert "test-only-certificate" not in caplog.text


@pytest.mark.parametrize("include_ca_path", [False, True])
def test_staging_logs_ca_diagnostics_before_rejecting_missing_certificate(
    monkeypatch, tmp_path, caplog, include_ca_path
):
    from sqlalchemy.engine import make_url

    _set_staging_base(monkeypatch, tmp_path)
    monkeypatch.setenv("CLIENT_IP_SOURCE", "cloudflare")
    monkeypatch.setenv("CLIENT_IP_REQUIRE_HEADER", "true")

    query = {"sslmode": "verify-full"}
    missing_ca_path = tmp_path / "missing-supabase-ca.crt"
    if include_ca_path:
        query["sslrootcert"] = str(missing_ca_path)
    database_url = make_url(
        "postgresql+psycopg://tuntas:diagnostic-only-password"
        "@127.0.0.1:5432/tuntas"
    ).set(query=query)
    monkeypatch.setenv(
        "DATABASE_URL",
        database_url.render_as_string(hide_password=False),
    )

    with caplog.at_level(logging.WARNING, logger="app.core.config"):
        with pytest.raises(
            ValidationError,
            match="DATABASE_URL must reference an available PostgreSQL CA certificate",
        ):
            Settings()

    assert f"sslrootcert_found={include_ca_path}" in caplog.text
    assert "exists=False" in caplog.text
    assert "regular_file=False" in caplog.text
    assert "readable=False" in caplog.text
    assert "size_bytes=None" in caplog.text
    assert "diagnostic-only-password" not in caplog.text


def test_staging_rejects_database_url_without_verified_tls(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
    )
    monkeypatch.setenv("APP_ENV", "staging")
    monkeypatch.setenv("JWT_SECRET_KEY", "j" * 32)
    monkeypatch.setenv("OTP_VERIFIER_PEPPER", "p" * 32)
    monkeypatch.setenv("EMAIL_PROVIDER", "cloudflare")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "test-only-cloudflare-token")
    monkeypatch.setenv("EMAIL_FROM_ADDRESS", "FormyJob <no-reply@example.test>")
    with pytest.raises(ValidationError, match="sslmode=verify-full"):
        Settings()


def _set_staging_base(monkeypatch, tmp_path):
    from sqlalchemy.engine import make_url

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
    monkeypatch.setenv("EMAIL_PROVIDER", "cloudflare")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "test-only-cloudflare-token")
    monkeypatch.setenv("EMAIL_FROM_ADDRESS", "FormyJob <no-reply@example.test>")


def test_staging_requires_cloudflare_client_ip_source(monkeypatch, tmp_path):
    _set_staging_base(monkeypatch, tmp_path)
    monkeypatch.delenv("CLIENT_IP_SOURCE", raising=False)

    with pytest.raises(ValidationError, match="CLIENT_IP_SOURCE"):
        Settings()


def test_staging_requires_client_ip_header(monkeypatch, tmp_path):
    _set_staging_base(monkeypatch, tmp_path)
    monkeypatch.setenv("CLIENT_IP_SOURCE", "cloudflare")
    monkeypatch.setenv("CLIENT_IP_REQUIRE_HEADER", "false")

    with pytest.raises(ValidationError, match="CLIENT_IP_REQUIRE_HEADER"):
        Settings()


def test_client_ip_header_must_be_cloudflare(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
    )
    monkeypatch.setenv("CLIENT_IP_HEADER", "x-forwarded-for")

    with pytest.raises(ValidationError, match="CLIENT_IP_HEADER"):
        Settings()


def test_client_ip_header_is_normalized(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
    )
    monkeypatch.setenv("CLIENT_IP_HEADER", "cf-connecting-ip")

    settings = Settings()

    assert settings.client_ip_header == "CF-Connecting-IP"


def test_staging_rejects_cloudflare_without_token_configuration(monkeypatch, tmp_path):
    from sqlalchemy.engine import make_url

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
    monkeypatch.setenv("EMAIL_PROVIDER", "cloudflare")
    monkeypatch.delenv("CLOUDFLARE_API_TOKEN", raising=False)
    monkeypatch.setenv("EMAIL_FROM_ADDRESS", "FormyJob <no-reply@example.test>")
    monkeypatch.setenv("CLIENT_IP_SOURCE", "cloudflare")
    monkeypatch.setenv("CLIENT_IP_REQUIRE_HEADER", "true")
    with pytest.raises(ValidationError, match="CLOUDFLARE_API_TOKEN"):
        Settings()
