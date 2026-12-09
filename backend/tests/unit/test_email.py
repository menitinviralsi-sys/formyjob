import io
import json
from urllib.error import HTTPError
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


def test_resend_sender_hides_provider_response_and_credentials():
    sender = ResendEmailSender(_resend_settings())
    provider_body = b"secret test-resend-secret 87654321"
    error = HTTPError(
        RESEND_EMAILS_URL,
        401,
        "provider error",
        hdrs=None,
        fp=io.BytesIO(provider_body),
    )
    with patch("app.services.email._open_resend_request", side_effect=error):
        with pytest.raises(EmailDeliveryError) as raised:
            sender.send_otp(
                email="person@example.test",
                otp="87654321",
                purpose="REGISTRATION",
            )

    assert "test-resend-secret" not in str(raised.value)
    assert "87654321" not in str(raised.value)
    assert provider_body.decode() not in str(raised.value)


def test_create_email_sender_uses_resend_configuration():
    assert isinstance(create_email_sender(_resend_settings()), ResendEmailSender)


def test_resend_sender_rejects_unknown_otp_purpose():
    sender = ResendEmailSender(_resend_settings())

    with pytest.raises(EmailDeliveryError, match="Unsupported"):
        sender.send_otp(
            email="person@example.test",
            otp="12345678",
            purpose="PASSWORD_RESET",
        )
