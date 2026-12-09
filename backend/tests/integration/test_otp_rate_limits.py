from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from threading import Barrier
from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.db.models.auth import OtpIdentifierLimit, RegistrationOtpChallenge
from app.services.account_registration import (
    OtpAttemptLimit,
    OtpInvalid,
    _consume_identifier_limit,
    _identifier_hash,
    request_registration_otp,
    verify_registration_otp,
)
from app.services.email import EmailSender


class RecordingEmailSender(EmailSender):
    def __init__(self) -> None:
        self.otp_codes: list[str] = []

    def send_otp(self, *, email: str, otp: str, purpose: str) -> None:
        assert purpose in {"REGISTRATION", "INVITATION_ACCEPTANCE"}
        self.otp_codes.append(otp)

    def send_invitation(self, *, email: str, invitation_id: str) -> None:
        assert invitation_id


@pytest.fixture
def registration_factory(model_test_engine, model_test_schema) -> sessionmaker[Session]:
    return sessionmaker(bind=model_test_engine, class_=Session, expire_on_commit=False)


@pytest.fixture
def registration_settings(model_test_engine) -> Settings:
    return Settings(
        database_url=str(model_test_engine.url),
        app_env="test",
        jwt_secret_key="test-only-jwt-secret-not-a-production-secret",
        otp_verifier_pepper="test-only-otp-pepper-at-least-32-characters",
    )


def _unique_ip() -> str:
    token = uuid4().hex
    return f"2001:db8::{token[0:4]}:{token[4:8]}:{token[8:12]}:{token[12:16]}"


def test_failed_registration_verification_attempts_are_committed(
    registration_factory,
    registration_settings,
):
    email = f"{uuid4()}@otp-failed-attempts.test"
    sender = RecordingEmailSender()
    request_registration_otp(
        registration_factory,
        settings=registration_settings,
        sender=sender,
        email=email,
    )
    otp = sender.otp_codes[-1]
    wrong_otp = "0" * len(otp) if otp != "0" * len(otp) else "1" * len(otp)

    for expected_attempts in range(
        1,
        registration_settings.registration_otp_max_attempts + 1,
    ):
        with pytest.raises(OtpInvalid):
            verify_registration_otp(
                registration_factory,
                settings=registration_settings,
                email=email,
                otp=wrong_otp,
            )
        with registration_factory() as session:
            challenge = session.scalar(
                select(RegistrationOtpChallenge).where(
                    RegistrationOtpChallenge.email_normalized == email,
                    RegistrationOtpChallenge.purpose == "REGISTRATION",
                )
            )
            assert challenge is not None
            assert challenge.failed_attempts == expected_attempts

    with registration_factory() as session:
        challenge = session.scalar(
            select(RegistrationOtpChallenge).where(
                RegistrationOtpChallenge.email_normalized == email,
                RegistrationOtpChallenge.purpose == "REGISTRATION",
            )
        )
        assert challenge is not None
        assert challenge.status == "INVALIDATED"
        assert challenge.failed_attempts == registration_settings.registration_otp_max_attempts


def test_registration_request_ip_limit_is_persisted(
    registration_factory,
    registration_settings,
):
    source_ip = _unique_ip()
    sender = RecordingEmailSender()

    for _ in range(20):
        request_registration_otp(
            registration_factory,
            settings=registration_settings,
            sender=sender,
            email=f"{uuid4()}@otp-ip-limit.test",
            source_ip=source_ip,
        )

    with pytest.raises(OtpAttemptLimit):
        request_registration_otp(
            registration_factory,
            settings=registration_settings,
            sender=sender,
            email=f"{uuid4()}@otp-ip-limit.test",
            source_ip=source_ip,
        )

    with registration_factory() as session:
        row = session.get(
            OtpIdentifierLimit,
            _identifier_hash("IP", "REQUEST", source_ip),
        )
        assert row is not None
        assert row.request_count == 21
        assert row.blocked_until is not None
        assert row.blocked_until > datetime.now(timezone.utc)


def test_concurrent_first_insert_does_not_lose_updates(registration_factory):
    identifier_value = _unique_ip()
    barrier = Barrier(8)

    def consume() -> bool:
        barrier.wait(timeout=10)
        with registration_factory() as session:
            try:
                allowed = _consume_identifier_limit(
                    session,
                    identifier_type="IP",
                    identifier_value=identifier_value,
                    action_type="REQUEST",
                    now=datetime.now(timezone.utc),
                    limit=100,
                )
                session.commit()
                return allowed
            except Exception:
                session.rollback()
                raise

    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(executor.map(lambda _: consume(), range(8)))

    assert all(results)
    with registration_factory() as session:
        row = session.get(
            OtpIdentifierLimit,
            _identifier_hash("IP", "REQUEST", identifier_value),
        )
        assert row is not None
        assert row.request_count == 8


def test_concurrent_requests_do_not_exceed_limit(registration_factory):
    identifier_value = _unique_ip()
    barrier = Barrier(8)

    def consume() -> bool:
        barrier.wait(timeout=10)
        with registration_factory() as session:
            try:
                allowed = _consume_identifier_limit(
                    session,
                    identifier_type="IP",
                    identifier_value=identifier_value,
                    action_type="REQUEST",
                    now=datetime.now(timezone.utc),
                    limit=3,
                )
                session.commit()
                return allowed
            except Exception:
                session.rollback()
                raise

    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(executor.map(lambda _: consume(), range(8)))

    assert sum(results) == 3
    with registration_factory() as session:
        row = session.get(
            OtpIdentifierLimit,
            _identifier_hash("IP", "REQUEST", identifier_value),
        )
        assert row is not None
        assert row.request_count == 4
        assert row.blocked_until is not None
