from __future__ import annotations

import json
import smtplib
from email.message import EmailMessage
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from app.core.config import Settings


RESEND_EMAILS_URL = "https://api.resend.com/emails"

# User-facing product identity. Technical compatibility identifiers
# (provider endpoint, environment variable names, JWT issuer/audience)
# intentionally remain unchanged.
EMAIL_BRAND_NAME = "FormyJob"


class _NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _open_resend_request(request: Request):
    return build_opener(_NoRedirectHandler).open(request, timeout=10)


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

        try:
            with _open_resend_request(request) as response:
                result = json.loads(response.read())
        except (URLError, OSError, json.JSONDecodeError, UnicodeDecodeError):
            raise EmailDeliveryError("Email delivery is unavailable") from None

        if not isinstance(result, dict) or not isinstance(result.get("id"), str):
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
            raise EmailDeliveryError("Email service is not configured")
        return ResendEmailSender(settings)
    if not settings.smtp_host or not settings.smtp_from_email:
        raise EmailDeliveryError("Email service is not configured")
    return SmtpEmailSender(settings)
