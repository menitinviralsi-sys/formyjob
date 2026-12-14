import io
import json
import logging
from urllib.error import HTTPError, URLError
from unittest.mock import patch

import pytest

from app.core.config import Settings
from app.services.email import (
    CLOUDFLARE_EMAIL_SENDING_URL,
    CloudflareEmailSender,
    EmailDeliveryError,
    SmtpEmailSender,
    create_email_sender,
)


class _FakeResponse:
    def __init__(
        self,
        body: bytes = (
            b'{"success":true,"errors":[],"result":{"message_id":"email-test-id"}}'
        ),
        status: int = 200,
    ) -> None:
        self.body = body
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def read(self) -> bytes:
        return self.body

    def getcode(self) -> int:
        return self.status


class _ReadCountingBody(io.BytesIO):
    def __init__(self, body: bytes) -> None:
        super().__init__(body)
        self.read_count = 0

    def read(self, *args, **kwargs) -> bytes:
        self.read_count += 1
        return super().read(*args, **kwargs)


def _cloudflare_settings(
    *,
    api_token: str | None = "test-cloudflare-secret",
) -> Settings:
    return Settings(
        database_url="postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
        app_env="test",
        email_provider="cloudflare",
        email_from_address="FormyJob <no-reply@example.test>",
        cloudflare_api_token=api_token,
    )


@pytest.mark.parametrize(
    ("purpose", "subject"),
    [
        ("REGISTRATION", "FormyJob account verification"),
        ("INVITATION_ACCEPTANCE", "FormyJob invitation verification"),
    ],
)
def test_cloudflare_sender_sends_otp_with_expected_request(purpose, subject):
    sender = CloudflareEmailSender(_cloudflare_settings())
    with patch(
        "app.services.email._open_cloudflare_request",
        return_value=_FakeResponse(),
    ) as open_request:
        sender.send_otp(
            email="invitee@example.test",
            otp="12345678",
            purpose=purpose,
        )

    request = open_request.call_args.args[0]
    assert request.full_url == CLOUDFLARE_EMAIL_SENDING_URL
    assert request.get_method() == "POST"
    assert request.get_header("Authorization") == "Bearer test-cloudflare-secret"
    assert request.get_header("Content-type") == "application/json"
    payload = json.loads(request.data)
    assert payload["from"] == "FormyJob <no-reply@example.test>"
    assert payload["to"] == ["invitee@example.test"]
    assert payload["subject"] == subject
    assert "12345678" in payload["text"]


def test_cloudflare_sender_rejects_unsuccessful_provider_response(caplog):
    sender = CloudflareEmailSender(_cloudflare_settings())
    provider_body = json.dumps(
        {
            "success": False,
            "errors": [{"message": "token=provider-secret otp=87654321"}],
            "result": None,
        }
    ).encode()
    with patch(
        "app.services.email._open_cloudflare_request",
        return_value=_FakeResponse(provider_body),
    ):
        with caplog.at_level(logging.WARNING, logger="app.services.email"):
            with pytest.raises(EmailDeliveryError, match="unavailable"):
                sender.send_otp(
                    email="person@example.test",
                    otp="87654321",
                    purpose="REGISTRATION",
                )

    assert "provider_success=False" in caplog.text
    assert "provider_error_count=1" in caplog.text
    assert "provider-secret" not in caplog.text
    assert "87654321" not in caplog.text
    assert "person@example.test" not in caplog.text


def test_cloudflare_sender_rejects_http_error_without_logging_response(caplog):
    sender = CloudflareEmailSender(_cloudflare_settings())
    provider_body = _ReadCountingBody(
        b'{"errors":[{"message":"token=provider-secret otp=87654321"}]}'
    )
    error = HTTPError(
        CLOUDFLARE_EMAIL_SENDING_URL,
        403,
        "Forbidden",
        hdrs=None,
        fp=provider_body,
    )
    with patch("app.services.email._open_cloudflare_request", side_effect=error):
        with caplog.at_level(logging.WARNING, logger="app.services.email"):
            with pytest.raises(EmailDeliveryError, match="unavailable") as raised:
                sender.send_otp(
                    email="person@example.test",
                    otp="87654321",
                    purpose="REGISTRATION",
                )

    assert "http_status=403" in caplog.text
    assert "exception_type=HTTPError" in caplog.text
    assert "test-cloudflare-secret" not in str(raised.value)
    assert "provider-secret" not in caplog.text
    assert "87654321" not in caplog.text
    assert "person@example.test" not in caplog.text
    assert provider_body.read_count == 0
    assert provider_body.closed


def test_cloudflare_sender_logs_timeout_without_sensitive_values(caplog):
    sender = CloudflareEmailSender(_cloudflare_settings())
    timeout = TimeoutError("timeout for person@example.test otp=87654321")
    with patch("app.services.email._open_cloudflare_request", side_effect=timeout):
        with caplog.at_level(logging.WARNING, logger="app.services.email"):
            with pytest.raises(EmailDeliveryError, match="unavailable"):
                sender.send_otp(
                    email="person@example.test",
                    otp="87654321",
                    purpose="REGISTRATION",
                )

    assert "exception_type=TimeoutError" in caplog.text
    assert "http_status=unavailable" in caplog.text
    assert "person@example.test" not in caplog.text
    assert "87654321" not in caplog.text


def test_cloudflare_sender_logs_network_failure_without_sensitive_values(caplog):
    sender = CloudflareEmailSender(_cloudflare_settings())
    error = URLError("connection failed for person@example.test otp=87654321")
    with patch("app.services.email._open_cloudflare_request", side_effect=error):
        with caplog.at_level(logging.WARNING, logger="app.services.email"):
            with pytest.raises(EmailDeliveryError):
                sender.send_otp(
                    email="person@example.test",
                    otp="87654321",
                    purpose="REGISTRATION",
                )

    assert "exception_type=URLError" in caplog.text
    assert "http_status=unavailable" in caplog.text
    assert "person@example.test" not in caplog.text
    assert "87654321" not in caplog.text


def test_create_email_sender_rejects_missing_cloudflare_token():
    settings = _cloudflare_settings(api_token=None)

    with patch("app.services.email._open_cloudflare_request") as open_request:
        with pytest.raises(EmailDeliveryError, match="not configured"):
            create_email_sender(settings)

    open_request.assert_not_called()


def test_create_email_sender_uses_cloudflare_configuration(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
    )
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("EMAIL_PROVIDER", "cloudflare")
    monkeypatch.setenv("EMAIL_FROM_ADDRESS", "FormyJob <no-reply@example.test>")
    monkeypatch.setenv("CLOUDFLARE_API_TOKEN", "test-cloudflare-secret")

    settings = Settings()
    sender = create_email_sender(settings)

    assert isinstance(sender, CloudflareEmailSender)
    assert sender.settings is settings


def test_cloudflare_sender_rejects_unknown_otp_purpose():
    sender = CloudflareEmailSender(_cloudflare_settings())

    with pytest.raises(EmailDeliveryError, match="Unsupported"):
        sender.send_otp(
            email="person@example.test",
            otp="12345678",
            purpose="PASSWORD_RESET",
        )


def test_smtp_sender_accepts_invitation_acceptance_otp(monkeypatch):
    settings = Settings(
        database_url="postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
        app_env="test",
        smtp_host="smtp.example.test",
        smtp_from_email="FormyJob <no-reply@example.test>",
    )
    sender = SmtpEmailSender(settings)
    sent = []
    monkeypatch.setattr(sender, "_send", lambda **kwargs: sent.append(kwargs))

    sender.send_otp(
        email="invitee@example.test",
        otp="12345678",
        purpose="INVITATION_ACCEPTANCE",
    )

    assert sent[0]["subject"] == "FormyJob invitation verification"
    assert "12345678" in sent[0]["body"]
