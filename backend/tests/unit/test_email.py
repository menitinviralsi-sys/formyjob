import io
import json
import logging
from email.message import Message
from urllib.error import HTTPError, URLError
from unittest.mock import patch

import pytest

from app.core.config import Settings
from app.services.email import (
    CLOUDFLARE_EMAIL_SENDING_URL,
    RESEND_EMAILS_URL,
    CloudflareEmailSender,
    EmailDeliveryError,
    ResendEmailSender,
    SmtpEmailSender,
    _sanitize_resend_diagnostic,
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


def _resend_settings(
    *,
    api_key: str | None = "re_test-resend-secret-123",
) -> Settings:
    return Settings(
        database_url="postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
        app_env="test",
        email_provider="resend",
        email_from_address="FormyJob <no-reply@formyjob.my.id>",
        resend_api_key=api_key,
    )


@pytest.mark.parametrize(
    "message",
    [
        "Cloudflare access denied by edge policy.",
        "error code: 1015",
        "Cloudflare edge-tokenization policy; access token handling",
    ],
)
def test_resend_sanitizer_preserves_cloudflare_error_text(message):
    assert _sanitize_resend_diagnostic(message) == message


def test_resend_sanitizer_redacts_credentials_and_personal_data():
    message = (
        "api_key=hidden-api-key Authorization: Bearer hidden-bearer "
        "access_token=hidden-access-token password=hidden-password "
        "otp=12345678 person@example.test 192.0.2.10"
    )

    sanitized = _sanitize_resend_diagnostic(message)

    for sensitive_value in (
        "hidden-api-key",
        "hidden-bearer",
        "hidden-access-token",
        "hidden-password",
        "12345678",
        "person@example.test",
        "192.0.2.10",
    ):
        assert sensitive_value not in sanitized


@pytest.mark.parametrize(
    ("purpose", "subject"),
    [
        ("REGISTRATION", "FormyJob account verification"),
        ("INVITATION_ACCEPTANCE", "FormyJob invitation verification"),
    ],
)
def test_resend_sender_sends_otp_with_expected_request(purpose, subject):
    sender = ResendEmailSender(_resend_settings())
    with patch(
        "app.services.email._open_resend_request",
        return_value=_FakeResponse(b'{"id":"resend-email-id"}'),
    ) as open_request:
        sender.send_otp(
            email="invitee@example.test",
            otp="12345678",
            purpose=purpose,
        )

    request = open_request.call_args.args[0]
    assert request.full_url == RESEND_EMAILS_URL
    assert request.get_method() == "POST"
    assert request.get_header("Authorization") == "Bearer re_test-resend-secret-123"
    assert request.get_header("Content-type") == "application/json"
    assert request.get_header("Accept") == "application/json"
    assert request.get_header("User-agent") == (
        "FormyJob/1.0 (email-delivery; https://formyjob.my.id)"
    )
    payload = json.loads(request.data)
    assert payload["from"] == "FormyJob <no-reply@formyjob.my.id>"
    assert payload["to"] == ["invitee@example.test"]
    assert payload["subject"] == subject
    assert "12345678" in payload["text"]


@pytest.mark.parametrize(
    ("status", "name", "message"),
    [
        (
            401,
            "authentication_error",
            "Invalid API key re_test-resend-secret-123 for invitee@example.test; otp=12345678",
        ),
        (
            403,
            "validation_error",
            "Sender no-reply@formyjob.my.id is not allowed; otp=12345678",
        ),
        (
            429,
            "rate_limit_exceeded",
            "Rate limit reached for invitee@example.test; code=12345678",
        ),
    ],
)
def test_resend_sender_logs_sanitized_http_error_details(
    caplog, status, name, message
):
    sender = ResendEmailSender(_resend_settings())
    provider_body = _ReadCountingBody(
        json.dumps({"name": name, "message": message}).encode()
    )
    error = HTTPError(
        RESEND_EMAILS_URL,
        status,
        "Provider rejected request",
        hdrs=None,
        fp=provider_body,
    )

    with patch("app.services.email._open_resend_request", side_effect=error):
        with caplog.at_level(logging.WARNING, logger="app.services.email"):
            with pytest.raises(EmailDeliveryError, match="unavailable"):
                sender.send_otp(
                    email="invitee@example.test",
                    otp="12345678",
                    purpose="REGISTRATION",
                )

    assert f"http_status={status}" in caplog.text
    assert f"provider_error_name={name}" in caplog.text
    assert "message=" in caplog.text
    assert {
        401: "Invalid API key",
        403: "Sender [redacted-email] is not allowed",
        429: "Rate limit reached",
    }[status] in caplog.text
    assert "re_test-resend-secret-123" not in caplog.text
    assert "Bearer " not in caplog.text
    assert "invitee@example.test" not in caplog.text
    assert "no-reply@formyjob.my.id" not in caplog.text
    assert "12345678" not in caplog.text
    assert provider_body.read_count == 1
    assert provider_body.closed


def test_resend_sender_logs_missing_details_for_invalid_error_json(caplog):
    sender = ResendEmailSender(_resend_settings())
    provider_body = _ReadCountingBody(b"not-json")
    error = HTTPError(
        RESEND_EMAILS_URL,
        403,
        "Forbidden",
        hdrs=None,
        fp=provider_body,
    )

    with patch("app.services.email._open_resend_request", side_effect=error):
        with caplog.at_level(logging.WARNING, logger="app.services.email"):
            with pytest.raises(EmailDeliveryError):
                sender.send_otp(
                    email="invitee@example.test",
                    otp="12345678",
                    purpose="REGISTRATION",
                )

    assert "http_status=403" in caplog.text
    assert "provider_error_name=unavailable" in caplog.text
    assert "response_format=other" in caplog.text
    assert "response_body_excerpt=not-json" in caplog.text
    assert "message=not-json" in caplog.text
    assert "invitee@example.test" not in caplog.text
    assert "12345678" not in caplog.text
    assert provider_body.read_count == 1
    assert provider_body.closed


def test_resend_sender_logs_http_status_when_error_has_no_details(caplog):
    sender = ResendEmailSender(_resend_settings())
    error = HTTPError(
        RESEND_EMAILS_URL,
        401,
        "Unauthorized",
        hdrs=None,
        fp=io.BytesIO(b"{}"),
    )

    with patch("app.services.email._open_resend_request", side_effect=error):
        with caplog.at_level(logging.WARNING, logger="app.services.email"):
            with pytest.raises(EmailDeliveryError):
                sender.send_otp(
                    email="invitee@example.test",
                    otp="12345678",
                    purpose="REGISTRATION",
                )

    assert "http_status=401" in caplog.text
    assert "provider_error_name=unavailable" in caplog.text
    assert "message=unavailable" in caplog.text


def test_resend_sender_classifies_empty_403_response(caplog):
    sender = ResendEmailSender(_resend_settings())
    headers = Message()
    headers["Server"] = "resend-edge"
    headers["Content-Type"] = "application/json"
    provider_body = _ReadCountingBody(b"")
    error = HTTPError(
        RESEND_EMAILS_URL,
        403,
        "Forbidden",
        hdrs=headers,
        fp=provider_body,
    )

    with patch("app.services.email._open_resend_request", side_effect=error):
        with caplog.at_level(logging.WARNING, logger="app.services.email"):
            with pytest.raises(EmailDeliveryError):
                sender.send_otp(
                    email="invitee@example.test",
                    otp="12345678",
                    purpose="REGISTRATION",
                )

    assert "http_status=403" in caplog.text
    assert "response_server=resend-edge" in caplog.text
    assert "response_content_type=application/json" in caplog.text
    assert "response_format=empty" in caplog.text
    assert "response_body_excerpt=unavailable" in caplog.text
    assert "provider_error_name=unavailable" in caplog.text
    assert provider_body.read_count == 1
    assert provider_body.closed


def test_resend_sender_logs_allowlisted_metadata_for_json_403(caplog):
    sender = ResendEmailSender(_resend_settings())
    headers = Message()
    headers["Server"] = "resend-edge"
    headers["Content-Type"] = "application/json; charset=utf-8"
    headers["X-Resend-ID"] = "resend-request-123"
    headers["CF-Ray"] = "9fabcdef01234567-SJC"
    provider_body = _ReadCountingBody(
        json.dumps(
            {
                "name": "validation_error",
                "message": (
                    "Invalid key re_test-resend-secret-123 for "
                    "invitee@example.test; otp=12345678"
                ),
            }
        ).encode()
    )
    error = HTTPError(
        RESEND_EMAILS_URL,
        403,
        "Forbidden",
        hdrs=headers,
        fp=provider_body,
    )

    with patch("app.services.email._open_resend_request", side_effect=error):
        with caplog.at_level(logging.WARNING, logger="app.services.email"):
            with pytest.raises(EmailDeliveryError):
                sender.send_otp(
                    email="invitee@example.test",
                    otp="12345678",
                    purpose="REGISTRATION",
                )

    assert "http_status=403" in caplog.text
    assert "response_server=resend-edge" in caplog.text
    assert "response_content_type=application/json; charset=utf-8" in caplog.text
    assert "response_cf_ray=9fabcdef01234567-SJC" in caplog.text
    assert "response_resend_id=resend-request-123" in caplog.text
    assert "response_format=json" in caplog.text
    assert "provider_error_name=validation_error" in caplog.text
    assert "response_body_excerpt=" in caplog.text
    assert "Invalid key [redacted]" in caplog.text
    assert "Authorization" not in caplog.text
    assert "Bearer " not in caplog.text
    assert "re_test-resend-secret-123" not in caplog.text
    assert "invitee@example.test" not in caplog.text
    assert "12345678" not in caplog.text
    assert provider_body.read_count == 1
    assert provider_body.closed


def test_resend_sender_logs_intermediary_metadata_for_html_403_with_safe_excerpt(
    caplog,
):
    sender = ResendEmailSender(_resend_settings())
    headers = Message()
    headers["Server"] = "cloudflare"
    headers["Content-Type"] = "text/html; charset=UTF-8"
    headers["CF-Ray"] = "9fabcdef0123-LAX"
    headers["X-Request-ID"] = "proxy-request-12345678"
    provider_body = _ReadCountingBody(
        b"<html><body>Proxy denied re_test-resend-secret-123 "
        b"for invitee@example.test; otp=12345678</body></html>"
    )
    error = HTTPError(
        RESEND_EMAILS_URL,
        403,
        "Forbidden",
        hdrs=headers,
        fp=provider_body,
    )

    with patch("app.services.email._open_resend_request", side_effect=error):
        with caplog.at_level(logging.WARNING, logger="app.services.email"):
            with pytest.raises(EmailDeliveryError):
                sender.send_otp(
                    email="invitee@example.test",
                    otp="12345678",
                    purpose="REGISTRATION",
                )

    assert "http_status=403" in caplog.text
    assert "response_server=cloudflare" in caplog.text
    assert "response_content_type=text/html; charset=UTF-8" in caplog.text
    assert "response_cf_ray=9fabcdef0123-LAX" in caplog.text
    assert "response_request_id=proxy-request-[redacted]" in caplog.text
    assert "response_format=html" in caplog.text
    assert "response_body_excerpt=<html><body>Proxy denied [redacted]" in caplog.text
    assert "Proxy denied" in caplog.text
    assert "Authorization" not in caplog.text
    assert "Bearer " not in caplog.text
    assert "re_test-resend-secret-123" not in caplog.text
    assert "invitee@example.test" not in caplog.text
    assert "12345678" not in caplog.text
    assert provider_body.read_count == 1
    assert provider_body.closed


def test_resend_sender_logs_sanitized_text_plain_403_excerpt_up_to_1000_chars(
    caplog,
):
    sender = ResendEmailSender(_resend_settings())
    headers = Message()
    headers["Server"] = "cloudflare"
    headers["Content-Type"] = "text/plain; charset=UTF-8"
    headers["CF-Ray"] = "a69efb6aef135739-SIN"
    provider_body = _ReadCountingBody(
        b"Cloudflare access denied. error code: 1015; "
        b"edge-tokenization policy. Authorization: Bearer "
        b"re_test-resend-secret-123. access_token=opaque-access-token; "
        b"password=temporary-password. Recipient invitee@example.test; "
        b"otp=12345678; source=192.0.2.10. "
        + b"detail " * 200
    )
    error = HTTPError(
        RESEND_EMAILS_URL,
        403,
        "Forbidden",
        hdrs=headers,
        fp=provider_body,
    )

    with patch("app.services.email._open_resend_request", side_effect=error):
        with caplog.at_level(logging.WARNING, logger="app.services.email"):
            with pytest.raises(EmailDeliveryError):
                sender.send_otp(
                    email="invitee@example.test",
                    otp="12345678",
                    purpose="REGISTRATION",
                )

    assert "http_status=403" in caplog.text
    assert "response_server=cloudflare" in caplog.text
    assert "response_content_type=text/plain; charset=UTF-8" in caplog.text
    assert "response_cf_ray=a69efb6aef135739-SIN" in caplog.text
    assert "response_format=text" in caplog.text
    assert "Cloudflare access denied" in caplog.text
    assert "error code: 1015" in caplog.text
    assert "edge-tokenization policy" in caplog.text
    assert "Authorization" not in caplog.text
    assert "Bearer " not in caplog.text
    assert "re_test-resend-secret-123" not in caplog.text
    assert "opaque-access-token" not in caplog.text
    assert "temporary-password" not in caplog.text
    assert "invitee@example.test" not in caplog.text
    assert "12345678" not in caplog.text
    assert "192.0.2.10" not in caplog.text
    log_message = caplog.records[-1].getMessage()
    excerpt = log_message.split("response_body_excerpt=", 1)[1].split(
        " provider_error_name=", 1
    )[0]
    assert len(excerpt) <= 1000
    assert provider_body.read_count == 1
    assert provider_body.closed


def test_resend_sender_rejects_success_response_with_invalid_json(caplog):
    sender = ResendEmailSender(_resend_settings())
    with patch(
        "app.services.email._open_resend_request",
        return_value=_FakeResponse(b"not-json"),
    ):
        with caplog.at_level(logging.WARNING, logger="app.services.email"):
            with pytest.raises(EmailDeliveryError, match="unavailable"):
                sender.send_otp(
                    email="invitee@example.test",
                    otp="12345678",
                    purpose="REGISTRATION",
                )

    assert "exception_type=JSONDecodeError" in caplog.text
    assert "invitee@example.test" not in caplog.text
    assert "12345678" not in caplog.text


def test_resend_sender_logs_timeout_without_sensitive_values(caplog):
    sender = ResendEmailSender(_resend_settings())
    timeout = TimeoutError("timeout for invitee@example.test otp=12345678")
    with patch("app.services.email._open_resend_request", side_effect=timeout):
        with caplog.at_level(logging.WARNING, logger="app.services.email"):
            with pytest.raises(EmailDeliveryError):
                sender.send_otp(
                    email="invitee@example.test",
                    otp="12345678",
                    purpose="REGISTRATION",
                )

    assert "exception_type=TimeoutError" in caplog.text
    assert "http_status=unavailable" in caplog.text
    assert "message=Request timed out" in caplog.text
    assert "invitee@example.test" not in caplog.text
    assert "12345678" not in caplog.text


def test_resend_sender_logs_network_error_without_sensitive_values(caplog):
    sender = ResendEmailSender(_resend_settings())
    error = URLError("connection failed for invitee@example.test otp=12345678")
    with patch("app.services.email._open_resend_request", side_effect=error):
        with caplog.at_level(logging.WARNING, logger="app.services.email"):
            with pytest.raises(EmailDeliveryError):
                sender.send_otp(
                    email="invitee@example.test",
                    otp="12345678",
                    purpose="REGISTRATION",
                )

    assert "exception_type=URLError" in caplog.text
    assert "http_status=unavailable" in caplog.text
    assert "connection failed" in caplog.text
    assert "invitee@example.test" not in caplog.text
    assert "12345678" not in caplog.text


def test_create_email_sender_uses_resend_without_cloudflare_token(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
    )
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("EMAIL_PROVIDER", "resend")
    monkeypatch.setenv("EMAIL_FROM_ADDRESS", "FormyJob <no-reply@formyjob.my.id>")
    monkeypatch.setenv("RESEND_API_KEY", "re_test-resend-secret-123")
    monkeypatch.delenv("CLOUDFLARE_API_TOKEN", raising=False)

    settings = Settings()
    sender = create_email_sender(settings)

    assert isinstance(sender, ResendEmailSender)
    assert sender.settings is settings


def test_create_email_sender_rejects_missing_resend_api_key():
    settings = _resend_settings(api_key=None)

    with patch("app.services.email._open_resend_request") as open_request:
        with pytest.raises(EmailDeliveryError, match="not configured"):
            create_email_sender(settings)

    open_request.assert_not_called()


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
