from __future__ import annotations

import json
import logging
import smtplib
from contextlib import suppress
from email.message import EmailMessage
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from app.core.config import Settings


CLOUDFLARE_EMAIL_SENDING_URL = (
    "https://api.cloudflare.com/client/v4/accounts/"
    "010c2101260bc3e621c5604a4d364c63/email/sending/send"
)

EMAIL_BRAND_NAME = "FormyJob"
logger = logging.getLogger(__name__)


class _NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _open_cloudflare_request(request: Request):
    return build_opener(_NoRedirectHandler).open(request, timeout=10)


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
