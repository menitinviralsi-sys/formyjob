from __future__ import annotations

import json
import logging
import re
import smtplib
from contextlib import suppress
from email.message import EmailMessage
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from app.core.config import Settings


RESEND_EMAILS_URL = "https://api.resend.com/emails"

# User-facing product identity. Technical compatibility identifiers
# (provider endpoint, environment variable names, JWT issuer/audience)
# intentionally remain unchanged.
EMAIL_BRAND_NAME = "FormyJob"
logger = logging.getLogger(__name__)

_RESEND_SENSITIVE_PATTERNS = (
    (re.compile(r"(?i)\bBearer\s+\S+"), "Bearer [redacted]"),
    (re.compile(r"\bre_[A-Za-z0-9_-]{8,}\b"), "[redacted-api-key]"),
    (
        re.compile(
            r"\beyJ[A-Za-z0-9_-]*\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b"
        ),
        "[redacted-token]",
    ),
    (
        re.compile(
            r"(?i)\b(api[_ -]?key|token|password|otp|code)\s*[:=]\s*[^,\s;]+"
        ),
        r"\1=[redacted]",
    ),
    (
        re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE),
        "[redacted-email]",
    ),
    (re.compile(r"(?<!\d)\d{6,10}(?!\d)"), "[redacted-code]"),
)


class _NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _open_resend_request(request: Request):
    return build_opener(_NoRedirectHandler).open(request, timeout=10)


def _sanitize_error_message(message: object) -> str:
    sanitized = re.sub(r"[\r\n\t]+", " ", str(message))
    for pattern, replacement in _RESEND_SENSITIVE_PATTERNS:
        sanitized = pattern.sub(replacement, sanitized)
    return sanitized[:240]


def _log_resend_failure(
    error: BaseException,
    *,
    http_status: int | None = None,
    provider_error_name: str | None = None,
    provider_error_message: str | None = None,
) -> None:
    fallback_message = error.reason if isinstance(error, URLError) else error
    logger.warning(
        "Resend email request failed: exception_type=%s http_status=%s "
        "provider_error_name=%s message=%s",
        type(error).__name__,
        http_status if http_status is not None else "unavailable",
        _sanitize_error_message(provider_error_name or "unavailable"),
        _sanitize_error_message(provider_error_message or fallback_message),
    )


def _read_resend_error_fields(error: HTTPError) -> tuple[str | None, str | None]:
    try:
        body = error.read()
    except (HTTPException, OSError, ValueError):
        body = b""
    finally:
        with suppress(OSError, ValueError):
            error.close()

    try:
        response = json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, None
    if not isinstance(response, dict):
        return None, None

    name = response.get("name")
    message = response.get("message")
    return (
        name if isinstance(name, str) else None,
        message if isinstance(message, str) else None,
    )


class EmailDeliveryError(RuntimeError):
    pass


class EmailSender:
    def send_otp(self, *, email: str, otp: str, purpose: str) -> None:
        raise NotImplementedError

    def send_invitation(self, *, email: str, invitation_id: str) -> None:
        raise NotImplementedError


class SmtpEmailSender(EmailSender):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def _send(self, *, recipient: str, subject: str, body: str) -> None:
        host = self.settings.smtp_host
        if not host:
            raise EmailDeliveryError("Email service is not configured")
        if not self.settings.smtp_from_email:
            raise EmailDeliveryError("Email service is not configured")

        message = EmailMessage()
        message["From"] = self.settings.smtp_from_email
        message["To"] = recipient
        message["Subject"] = subject
        message.set_content(body)

        try:
            if self.settings.smtp_use_tls:
                with smtplib.SMTP(
                    host,
                    self.settings.smtp_port,
                    timeout=10,
                ) as smtp:
                    smtp.starttls()
                    if self.settings.smtp_username:
                        smtp.login(
                            self.settings.smtp_username,
                            self.settings.smtp_password or "",
                        )
                    smtp.send_message(message)
            else:
                with smtplib.SMTP(
                    host,
                    self.settings.smtp_port,
                    timeout=10,
                ) as smtp:
                    if self.settings.smtp_username:
                        smtp.login(
                            self.settings.smtp_username,
                            self.settings.smtp_password or "",
                        )
                    smtp.send_message(message)
        except (smtplib.SMTPException, OSError) as exc:
            raise EmailDeliveryError("Email delivery is unavailable") from exc

    def send_otp(self, *, email: str, otp: str, purpose: str) -> None:
        if purpose not in {"REGISTRATION", "INVITATION_ACCEPTANCE"}:
            raise EmailDeliveryError("Unsupported email verification purpose")
        subject = (
            f"{EMAIL_BRAND_NAME} account verification"
            if purpose == "REGISTRATION"
            else f"{EMAIL_BRAND_NAME} invitation verification"
        )
        self._send(
            recipient=email,
            subject=subject,
            body=f"Use this verification code: {otp}",
        )

    def send_invitation(self, *, email: str, invitation_id: str) -> None:
        self._send(
            recipient=email,
            subject=f"{EMAIL_BRAND_NAME} invitation",
            body=f"Open {EMAIL_BRAND_NAME} and accept invitation {invitation_id}.",
        )


class ResendEmailSender(EmailSender):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def _send(self, *, recipient: str, subject: str, body: str) -> None:
        api_key = self.settings.resend_api_key
        sender = self.settings.email_from_address
        if (
            not api_key
            or api_key != api_key.strip()
            or "\r" in api_key
            or "\n" in api_key
            or not sender
        ):
            logger.warning(
                "Resend email service is not configured: api_key_present=%s "
                "email_from_address_present=%s",
                bool(api_key and api_key.strip()),
                bool(sender and sender.strip()),
            )
            raise EmailDeliveryError("Email service is not configured")

        payload = json.dumps(
            {
                "from": sender,
                "to": [recipient],
                "subject": subject,
                "text": body,
            }
        ).encode("utf-8")
        request = Request(
            RESEND_EMAILS_URL,
            data=payload,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        response_status = None
        try:
            with _open_resend_request(request) as response:
                response_status = response.getcode()
                result = json.loads(response.read())
        except HTTPError as exc:
            provider_error_name, provider_error_message = _read_resend_error_fields(
                exc
            )
            _log_resend_failure(
                exc,
                http_status=exc.code,
                provider_error_name=provider_error_name,
                provider_error_message=provider_error_message,
            )
            raise EmailDeliveryError("Email delivery is unavailable") from None
        except (URLError, OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            _log_resend_failure(exc, http_status=response_status)
            raise EmailDeliveryError("Email delivery is unavailable") from None
        except Exception as exc:
            _log_resend_failure(exc, http_status=response_status)
            raise EmailDeliveryError("Email delivery is unavailable") from None

        if not isinstance(result, dict) or not isinstance(result.get("id"), str):
            logger.warning(
                "Resend email request failed: exception_type=InvalidProviderResponse "
                "http_status=%s message=%s",
                response_status if response_status is not None else "unavailable",
                "Successful response did not contain an email id",
            )
            raise EmailDeliveryError("Email provider returned an invalid response")

    def send_otp(self, *, email: str, otp: str, purpose: str) -> None:
        if purpose not in {"REGISTRATION", "INVITATION_ACCEPTANCE"}:
            raise EmailDeliveryError("Unsupported email verification purpose")
        subject = (
            f"{EMAIL_BRAND_NAME} account verification"
            if purpose == "REGISTRATION"
            else f"{EMAIL_BRAND_NAME} invitation verification"
        )
        self._send(recipient=email, subject=subject, body=f"Use this verification code: {otp}")

    def send_invitation(self, *, email: str, invitation_id: str) -> None:
        self._send(
            recipient=email,
            subject=f"{EMAIL_BRAND_NAME} invitation",
            body=f"Open {EMAIL_BRAND_NAME} and accept invitation {invitation_id}.",
        )


def create_email_sender(settings: Settings) -> EmailSender:
    if settings.email_provider == "resend":
        if not settings.resend_api_key or not settings.email_from_address:
            logger.warning(
                "Resend email service is not configured: api_key_present=%s "
                "email_from_address_present=%s",
                bool(settings.resend_api_key and settings.resend_api_key.strip()),
                bool(settings.email_from_address and settings.email_from_address.strip()),
            )
            raise EmailDeliveryError("Email service is not configured")
        return ResendEmailSender(settings)
    if not settings.smtp_host or not settings.smtp_from_email:
        raise EmailDeliveryError("Email service is not configured")
    return SmtpEmailSender(settings)
