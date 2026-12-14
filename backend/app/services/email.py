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


CLOUDFLARE_EMAIL_SENDING_URL = (
    "https://api.cloudflare.com/client/v4/accounts/"
    "010c2101260bc3e621c5604a4d364c63/email/sending/send"
)
RESEND_EMAILS_URL = "https://api.resend.com/emails"

EMAIL_BRAND_NAME = "FormyJob"
logger = logging.getLogger(__name__)

_RESEND_SENSITIVE_PATTERNS = (
    (re.compile(r"(?i)\bBearer\s+\S+"), "Bearer [redacted]"),
    (re.compile(r"\bre_[A-Za-z0-9_-]+\b"), "[redacted-api-key]"),
    (
        re.compile(
            r"\beyJ[A-Za-z0-9_-]*\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b"
        ),
        "[redacted-token]",
    ),
    (
        re.compile(
            r"""(?i)["']?(?:authorization|api[_ -]?key|api[_ -]?secret|"""
            r"""access[_ -]?token|"""
            r"""refresh[_ -]?token|client[_ -]?secret|private[_ -]?key|"""
            r"""token|password|secret|credential(?:s)?|otp(?:[_ -]?code)?|"""
            r"""verification[_ -]?code|one[_ -]?time[_ -]?code)["']?\s*[:=]"""
            r"""\s*(?:Bearer\s+)?["']?[^"',\s;}{]+["']?"""
        ),
        "[redacted-secret]",
    ),
    (
        re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE),
        "[redacted-email]",
    ),
    (
        re.compile(r"(?<!\d)(?:\d{1,3}\.){3}\d{1,3}(?!\d)"),
        "[redacted-ip]",
    ),
)
_RESEND_CODE_PATTERN = re.compile(r"(?<!\d)\d{6,10}(?!\d)")


class _NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _open_resend_request(request: Request):
    return build_opener(_NoRedirectHandler).open(request, timeout=10)


def _open_cloudflare_request(request: Request):
    return build_opener(_NoRedirectHandler).open(request, timeout=10)


def _sanitize_resend_diagnostic(
    value: object,
    *,
    sensitive_values: tuple[str, ...] = (),
    redact_code_patterns: bool = True,
    max_length: int = 240,
) -> str:
    sanitized = re.sub(r"[\x00-\x1f\x7f-\x9f]+", " ", str(value))
    for sensitive_value in sensitive_values:
        if sensitive_value:
            sanitized = re.sub(
                re.escape(sensitive_value),
                "[redacted]",
                sanitized,
                flags=re.IGNORECASE,
            )
    for pattern, replacement in _RESEND_SENSITIVE_PATTERNS:
        sanitized = pattern.sub(replacement, sanitized)
    if redact_code_patterns:
        sanitized = _RESEND_CODE_PATTERN.sub("[redacted-code]", sanitized)
    return sanitized[:max_length]


def _resend_response_header(error: HTTPError, name: str) -> str | None:
    headers = error.headers
    if headers is None:
        return None
    value = headers.get(name)
    if value is None:
        return None
    return str(value)


def _safe_resend_response_header(
    error: HTTPError, name: str, sensitive_values: tuple[str, ...]
) -> str:
    value = _resend_response_header(error, name)
    if not value:
        return "unavailable"
    sanitized = _sanitize_resend_diagnostic(
        value,
        sensitive_values=sensitive_values,
        redact_code_patterns=False,
    )[:120]
    return sanitized or "unavailable"


def _log_resend_failure(
    error: BaseException,
    *,
    http_status: int | None = None,
    provider_error_name: str | None = None,
    provider_error_message: str | None = None,
    response_server: str | None = None,
    response_content_type: str | None = None,
    response_cf_ray: str | None = None,
    response_resend_id: str | None = None,
    response_request_id: str | None = None,
    response_format: str | None = None,
    response_body_excerpt: str | None = None,
    sensitive_values: tuple[str, ...] = (),
) -> None:
    fallback_message: object = "unavailable"
    if provider_error_message:
        fallback_message = provider_error_message
    elif isinstance(error, HTTPError):
        fallback_message = "unavailable"
    elif isinstance(error, URLError):
        fallback_message = error.reason
    elif isinstance(error, TimeoutError):
        fallback_message = "Request timed out"

    logger.warning(
        "Resend email request failed: exception_type=%s http_status=%s "
        "response_server=%s response_content_type=%s response_cf_ray=%s "
        "response_resend_id=%s response_request_id=%s response_format=%s "
        "response_body_excerpt=%s provider_error_name=%s message=%s",
        type(error).__name__,
        http_status if http_status is not None else "unavailable",
        response_server or "unavailable",
        response_content_type or "unavailable",
        response_cf_ray or "unavailable",
        response_resend_id or "unavailable",
        response_request_id or "unavailable",
        response_format or "unavailable",
        _sanitize_resend_diagnostic(
            response_body_excerpt or "unavailable",
            sensitive_values=sensitive_values,
            max_length=1000,
        ),
        _sanitize_resend_diagnostic(
            provider_error_name or "unavailable",
            sensitive_values=sensitive_values,
        ),
        _sanitize_resend_diagnostic(
            fallback_message,
            sensitive_values=sensitive_values,
        ),
    )


def _read_resend_error_fields(
    error: HTTPError,
    *,
    sensitive_values: tuple[str, ...],
) -> tuple[str | None, str | None, str, str]:
    try:
        body = error.read(65536)
    except (HTTPException, OSError, ValueError):
        response_format = "unreadable"
        body = b""
    else:
        response_format = "read"
    finally:
        with suppress(OSError, ValueError):
            error.close()

    if response_format == "unreadable":
        return None, None, response_format, "unavailable"
    if not body.strip():
        return None, None, "empty", "unavailable"

    response_body_excerpt = _sanitize_resend_diagnostic(
        body.decode("utf-8", errors="replace"),
        sensitive_values=sensitive_values,
        max_length=1000,
    )
    try:
        response = json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        content_type = _resend_response_header(error, "Content-Type") or ""
        content_type = content_type.split(";", maxsplit=1)[0].strip().lower()
        body_start = body.lstrip().lower()
        is_html = content_type in {"text/html", "application/xhtml+xml"} or (
            body_start.startswith(b"<!doctype html")
            or body_start.startswith((b"<html", b"<head", b"<body"))
        )
        if is_html:
            response_format = "html"
        elif content_type.startswith("text/"):
            response_format = "text"
        else:
            response_format = "other"
        return None, response_body_excerpt, response_format, response_body_excerpt
    if not isinstance(response, dict):
        return None, None, "json", response_body_excerpt

    nested_error = response.get("error")
    name = response.get("name")
    message = response.get("message")
    if isinstance(nested_error, dict):
        name = name or nested_error.get("name")
        message = message or nested_error.get("message")
    elif isinstance(nested_error, str):
        message = message or nested_error

    return (
        name if isinstance(name, str) else None,
        message if isinstance(message, str) else None,
        "json",
        response_body_excerpt,
    )


def _log_cloudflare_failure(
    error: BaseException, *, http_status: int | None = None
) -> None:
    logger.warning(
        "Cloudflare email request failed: exception_type=%s http_status=%s",
        type(error).__name__,
        http_status if http_status is not None else "unavailable",
    )


class EmailDeliveryError(RuntimeError):
    pass


class EmailSender:
    def send_otp(self, *, email: str, otp: str, purpose: str) -> None:
        raise NotImplementedError

    def send_invitation(self, *, email: str, invitation_id: str) -> None:
        raise NotImplementedError


class ResendEmailSender(EmailSender):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def _send(
        self,
        *,
        recipient: str,
        subject: str,
        body: str,
        sensitive_values: tuple[str, ...] = (),
    ) -> None:
        api_key = self.settings.resend_api_key
        sender = self.settings.email_from_address
        if (
            not api_key
            or api_key != api_key.strip()
            or "\r" in api_key
            or "\n" in api_key
            or not sender
            or not sender.strip()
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
                "Accept": "application/json",
                "User-Agent": (
                    "FormyJob/1.0 (email-delivery; https://formyjob.my.id)"
                ),
            },
            method="POST",
        )
        sensitive_values = (api_key, recipient, body, *sensitive_values)

        response_status = None
        try:
            with _open_resend_request(request) as response:
                response_status = response.getcode()
                result = json.loads(response.read())
        except HTTPError as exc:
            (
                provider_error_name,
                provider_error_message,
                response_format,
                response_body_excerpt,
            ) = _read_resend_error_fields(
                exc,
                sensitive_values=sensitive_values,
            )
            response_request_id = _safe_resend_response_header(
                exc,
                "X-Request-ID",
                sensitive_values,
            )
            if response_request_id == "unavailable":
                response_request_id = _safe_resend_response_header(
                    exc,
                    "Request-ID",
                    sensitive_values,
                )
            _log_resend_failure(
                exc,
                http_status=exc.code,
                provider_error_name=provider_error_name,
                provider_error_message=provider_error_message,
                response_server=_safe_resend_response_header(
                    exc,
                    "Server",
                    sensitive_values,
                ),
                response_content_type=_safe_resend_response_header(
                    exc,
                    "Content-Type",
                    sensitive_values,
                ),
                response_cf_ray=_safe_resend_response_header(
                    exc,
                    "CF-Ray",
                    sensitive_values,
                ),
                response_resend_id=_safe_resend_response_header(
                    exc,
                    "X-Resend-ID",
                    sensitive_values,
                ),
                response_request_id=response_request_id,
                response_format=response_format,
                response_body_excerpt=response_body_excerpt,
                sensitive_values=sensitive_values,
            )
            raise EmailDeliveryError("Email delivery is unavailable") from None
        except (
            URLError,
            TimeoutError,
            OSError,
            HTTPException,
            json.JSONDecodeError,
            UnicodeDecodeError,
        ) as exc:
            _log_resend_failure(
                exc,
                http_status=response_status,
                sensitive_values=sensitive_values,
            )
            raise EmailDeliveryError("Email delivery is unavailable") from None

        if (
            response_status is None
            or not 200 <= response_status < 300
            or not isinstance(result, dict)
            or not isinstance(result.get("id"), str)
            or not result["id"]
        ):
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
        self._send(
            recipient=email,
            subject=subject,
            body=f"Use this verification code: {otp}",
            sensitive_values=(otp,),
        )

    def send_invitation(self, *, email: str, invitation_id: str) -> None:
        self._send(
            recipient=email,
            subject=f"{EMAIL_BRAND_NAME} invitation",
            body=f"Open {EMAIL_BRAND_NAME} and accept invitation {invitation_id}.",
        )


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


class CloudflareEmailSender(EmailSender):
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def _send(self, *, recipient: str, subject: str, body: str) -> None:
        api_token = self.settings.cloudflare_api_token
        sender = self.settings.email_from_address
        if (
            not api_token
            or api_token != api_token.strip()
            or "\r" in api_token
            or "\n" in api_token
            or not sender
            or not sender.strip()
        ):
            logger.warning(
                "Cloudflare email service is not configured: api_token_present=%s "
                "email_from_address_present=%s",
                bool(api_token and api_token.strip()),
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
            CLOUDFLARE_EMAIL_SENDING_URL,
            data=payload,
            headers={
                "Authorization": f"Bearer {api_token}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        response_status = None
        try:
            with _open_cloudflare_request(request) as response:
                response_status = response.getcode()
                result = json.loads(response.read())
        except HTTPError as exc:
            with suppress(OSError, ValueError):
                exc.close()
            _log_cloudflare_failure(exc, http_status=exc.code)
            raise EmailDeliveryError("Email delivery is unavailable") from None
        except (
            URLError,
            TimeoutError,
            OSError,
            json.JSONDecodeError,
            UnicodeDecodeError,
        ) as exc:
            _log_cloudflare_failure(exc, http_status=response_status)
            raise EmailDeliveryError("Email delivery is unavailable") from None

        if (
            response_status is None
            or not 200 <= response_status < 300
            or not isinstance(result, dict)
            or result.get("success") is not True
        ):
            logger.warning(
                "Cloudflare email request failed: exception_type=ProviderRejected "
                "http_status=%s provider_success=%s provider_error_count=%s",
                response_status if response_status is not None else "unavailable",
                result.get("success") if isinstance(result, dict) else "unavailable",
                len(result.get("errors", []))
                if isinstance(result, dict)
                and isinstance(result.get("errors"), list)
                else 0,
            )
            raise EmailDeliveryError("Email delivery is unavailable")

        provider_result = result.get("result")
        if (
            not isinstance(provider_result, dict)
            or not isinstance(provider_result.get("message_id"), str)
            or not provider_result["message_id"]
        ):
            logger.warning(
                "Cloudflare email request failed: exception_type=InvalidProviderResponse "
                "http_status=%s",
                response_status,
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
    if settings.email_provider == "cloudflare":
        if not settings.cloudflare_api_token or not settings.email_from_address:
            logger.warning(
                "Cloudflare email service is not configured: api_token_present=%s "
                "email_from_address_present=%s",
                bool(
                    settings.cloudflare_api_token
                    and settings.cloudflare_api_token.strip()
                ),
                bool(settings.email_from_address and settings.email_from_address.strip()),
            )
            raise EmailDeliveryError("Email service is not configured")
        return CloudflareEmailSender(settings)
    if not settings.smtp_host or not settings.smtp_from_email:
        raise EmailDeliveryError("Email service is not configured")
    return SmtpEmailSender(settings)
