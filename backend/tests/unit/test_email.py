import io
import json
import logging
from urllib.error import HTTPError, URLError
from unittest.mock import patch

import pytest

from app.core.config import Settings
from app.services.email import (
    EmailDeliveryError,
    RESEND_EMAILS_URL,
    ResendEmailSender,
    SmtpEmailSender,
    create_email_sender,
)


class _FakeResponse:
    def __init__(self, body: bytes = b'{"id":"email-test-id"}') -> None:
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def read(self) -> bytes:
        return self.body

    def getcode(self) -> int:
        return 200


class _ReadCountingBody(io.BytesIO):
    def __init__(self, body: bytes) -> None:
        super().__init__(body)
        self.read_count = 0

    def read(self, *args, **kwargs) -> bytes:
        self.read_count += 1
        return super().read(*args, **kwargs)


def _resend_settings() -> Settings:
    return Settings(
        database_url="postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
        app_env="test",
        email_provider="resend",
        email_from_address="FormyJob <no-reply@example.test>",
        resend_api_key="test-resend-secret",
    )


@pytest.mark.parametrize(
    ("purpose", "subject"),
    [
        ("REGISTRATION", "FormyJob account verification"),
        ("INVITATION_ACCEPTANCE", "FormyJob invitation verification"),
    ],
)
def test_resend_sender_sends_otp_purposes_over_https(purpose, subject):
    sender = ResendEmailSender(_resend_settings())
    with patch(
        "app.services.email._open_resend_request",
        return_value=_FakeResponse(),
    ) as open_request:
        sender.send_otp(
            email="invitee@example.test",
            otp="12345678",
            purpose=purpose,
        )

    request = open_request.call_args.args[0]
    assert request.full_url == RESEND_EMAILS_URL
    assert request.get_method() == "POST"
    assert request.get_header("Authorization") == "Bearer test-resend-secret"
    payload = json.loads(request.data)
    assert payload["from"] == "FormyJob <no-reply@example.test>"
    assert payload["to"] == ["invitee@example.test"]
    assert payload["subject"] == subject
    assert "12345678" in payload["text"]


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


def test_resend_sender_hides_provider_response_and_credentials(caplog):
    sender = ResendEmailSender(_resend_settings())
    provider_body = json.dumps(
        {
            "name": "validation_error api_key=re_testresendkey",
            "message": (
                "Invalid sender person@example.test otp=87654321 "
                "api_key=re_testresendkey password=password-secret "
                "token=opaque-token"
            ),
            "extra": "response-body-must-not-be-logged",
        }
    ).encode()
    response_stream = _ReadCountingBody(provider_body)
    error = HTTPError(
        RESEND_EMAILS_URL,
        403,
        "Forbidden",
        hdrs=None,
        fp=response_stream,
    )
    with patch("app.services.email._open_resend_request", side_effect=error):
        with caplog.at_level(logging.WARNING, logger="app.services.email"):
            with pytest.raises(EmailDeliveryError) as raised:
                sender.send_otp(
                    email="person@example.test",
                    otp="87654321",
                    purpose="REGISTRATION",
                )

    assert "test-resend-secret" not in str(raised.value)
    assert "87654321" not in str(raised.value)
    assert provider_body.decode() not in str(raised.value)
    assert "exception_type=HTTPError" in caplog.text
    assert "http_status=403" in caplog.text
    assert "provider_error_name=validation_error api_key=[redacted]" in caplog.text
    assert "message=Invalid sender [redacted-email]" in caplog.text
    assert "otp=[redacted]" in caplog.text
    assert "api_key=[redacted]" in caplog.text
    assert "password=[redacted]" in caplog.text
    assert "token=[redacted]" in caplog.text
    assert "test-resend-secret" not in caplog.text
    assert "re_testresendkey" not in caplog.text
    assert "password-secret" not in caplog.text
    assert "opaque-token" not in caplog.text
    assert "person@example.test" not in caplog.text
    assert "response-body-must-not-be-logged" not in caplog.text
    assert response_stream.read_count == 1
    assert response_stream.closed


def test_resend_sender_logs_network_failure_without_http_status(caplog):
    sender = ResendEmailSender(_resend_settings())
    error = URLError("connection failed for person@example.test otp=87654321")
    with patch("app.services.email._open_resend_request", side_effect=error):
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


def test_create_email_sender_uses_resend_configuration(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
    )
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("EMAIL_PROVIDER", "resend")
    monkeypatch.setenv("EMAIL_FROM_ADDRESS", "FormyJob <no-reply@example.test>")
    monkeypatch.setenv("RESEND_API_KEY", "test-resend-secret")

    settings = Settings()
    sender = create_email_sender(settings)

    assert isinstance(sender, ResendEmailSender)
    assert sender.settings is settings


def test_resend_sender_rejects_unknown_otp_purpose():
    sender = ResendEmailSender(_resend_settings())

    with pytest.raises(EmailDeliveryError, match="Unsupported"):
        sender.send_otp(
            email="person@example.test",
            otp="12345678",
            purpose="PASSWORD_RESET",
        )
