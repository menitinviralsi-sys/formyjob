from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from threading import Barrier
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.api import account_registration as account_registration_api
from app.core.config import Settings, get_settings
from app.db import session as database_session
from app.db.models.auth import RegistrationOtpChallenge
from app.main import app
from app.services import account_registration
from app.services.account_registration import (
    OtpExpired,
    OtpInvalid,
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
def otp_factory(model_test_engine: Engine, model_test_schema: None) -> sessionmaker[Session]:
    return sessionmaker(
        bind=model_test_engine,
        class_=Session,
        autoflush=False,
        expire_on_commit=False,
    )


@pytest.fixture
def otp_settings(model_test_engine: Engine) -> Settings:
    return Settings(
        database_url=str(model_test_engine.url),
        app_env="test",
        jwt_secret_key="test-only-jwt-secret-not-a-production-secret",
        otp_verifier_pepper="test-only-otp-pepper-at-least-32-characters",
        client_ip_source="cloudflare",
        client_ip_require_header=True,
    )


def _latest_challenge(
    factory: sessionmaker[Session],
    email: str,
    *,
    purpose: str = "REGISTRATION",
) -> RegistrationOtpChallenge:
    with factory() as session:
        challenge = session.scalar(
            select(RegistrationOtpChallenge)
            .where(
                RegistrationOtpChallenge.email_normalized == email,
                RegistrationOtpChallenge.purpose == purpose,
            )
            .order_by(
                RegistrationOtpChallenge.created_at.desc(),
                RegistrationOtpChallenge.id.desc(),
            )
        )
    assert challenge is not None
    return challenge


def _challenges(
    factory: sessionmaker[Session],
    email: str,
    *,
    purpose: str = "REGISTRATION",
) -> list[RegistrationOtpChallenge]:
    with factory() as session:
        rows = session.scalars(
            select(RegistrationOtpChallenge)
            .where(
                RegistrationOtpChallenge.email_normalized == email,
                RegistrationOtpChallenge.purpose == purpose,
            )
            .order_by(
                RegistrationOtpChallenge.created_at.asc(),
                RegistrationOtpChallenge.id.asc(),
            )
        ).all()
    return list(rows)


def _set_challenge_values(
    factory: sessionmaker[Session],
    challenge_id,
    **values,
) -> None:
    with factory.begin() as session:
        session.execute(
            update(RegistrationOtpChallenge)
            .where(RegistrationOtpChallenge.id == challenge_id)
            .values(**values)
        )


def _deterministic_otp_source(digits: str):
    iterator = iter(digits)

    def randbelow(_: int) -> int:
        return int(next(iterator))

    return randbelow


def test_registration_otp_lifetime_is_exactly_five_minutes(
    otp_factory: sessionmaker[Session],
    otp_settings: Settings,
):
    email = f"{uuid4()}@otp-lifetime.test"
    sender = RecordingEmailSender()

    request_registration_otp(
        otp_factory,
        settings=otp_settings,
        sender=sender,
        email=email,
    )

    challenge = _latest_challenge(otp_factory, email)
    assert challenge.status == "PENDING"
    assert challenge.expires_at - challenge.created_at == timedelta(seconds=300)
    assert challenge.expires_at - challenge.last_sent_at == timedelta(seconds=300)


def test_registration_otp_verifies_before_expiry(
    otp_factory: sessionmaker[Session],
    otp_settings: Settings,
):
    email = f"{uuid4()}@otp-valid.test"
    sender = RecordingEmailSender()
    request_registration_otp(
        otp_factory,
        settings=otp_settings,
        sender=sender,
        email=email,
    )

    verify_registration_otp(
        otp_factory,
        settings=otp_settings,
        email=email,
        otp=sender.otp_codes[-1],
    )

    challenge = _latest_challenge(otp_factory, email)
    assert challenge.status == "VERIFIED"
    assert challenge.verified_at is not None
    assert challenge.consumed_at is None


@pytest.mark.parametrize(
    "expiry_offset",
    [timedelta(0), timedelta(seconds=-1)],
    ids=["exactly_at_expiry", "after_expiry"],
)
def test_registration_otp_at_or_after_expiry_is_rejected(
    otp_factory: sessionmaker[Session],
    otp_settings: Settings,
    monkeypatch,
    expiry_offset: timedelta,
):
    email = f"{uuid4()}@otp-expired.test"
    sender = RecordingEmailSender()
    request_registration_otp(
        otp_factory,
        settings=otp_settings,
        sender=sender,
        email=email,
    )
    challenge = _latest_challenge(otp_factory, email)
    frozen_now = datetime(2030, 1, 1, 12, 0, tzinfo=timezone.utc)
    _set_challenge_values(
        otp_factory,
        challenge.id,
        expires_at=frozen_now + expiry_offset,
    )

    class FrozenDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return frozen_now if tz is None else frozen_now.astimezone(tz)

    monkeypatch.setattr(account_registration, "datetime", FrozenDateTime)

    with pytest.raises(OtpExpired):
        verify_registration_otp(
            otp_factory,
            settings=otp_settings,
            email=email,
            otp=sender.otp_codes[-1],
        )

    expired = _latest_challenge(otp_factory, email)
    assert expired.status == "EXPIRED"
    assert expired.verified_at is None


def test_new_registration_otp_invalidates_previous_code(
    otp_factory: sessionmaker[Session],
    otp_settings: Settings,
    monkeypatch,
):
    email = f"{uuid4()}@otp-resend.test"
    sender = RecordingEmailSender()
    monkeypatch.setattr(
        account_registration,
        "randbelow",
        _deterministic_otp_source("1111111122222222"),
    )

    request_registration_otp(
        otp_factory,
        settings=otp_settings,
        sender=sender,
        email=email,
    )
    first_code = sender.otp_codes[-1]
    first_challenge = _latest_challenge(otp_factory, email)
    _set_challenge_values(
        otp_factory,
        first_challenge.id,
        last_sent_at=datetime.now(timezone.utc)
        - timedelta(
            seconds=otp_settings.registration_otp_resend_cooldown_seconds + 5
        ),
    )

    request_registration_otp(
        otp_factory,
        settings=otp_settings,
        sender=sender,
        email=email,
    )
    second_code = sender.otp_codes[-1]
    assert first_code != second_code

    challenges = _challenges(otp_factory, email)
    assert [challenge.status for challenge in challenges] == [
        "INVALIDATED",
        "PENDING",
    ]
    assert challenges[0].invalidated_at is not None
    assert challenges[1].expires_at - challenges[1].created_at == timedelta(
        seconds=300
    )

    with pytest.raises(OtpInvalid):
        verify_registration_otp(
            otp_factory,
            settings=otp_settings,
            email=email,
            otp=first_code,
        )

    verify_registration_otp(
        otp_factory,
        settings=otp_settings,
        email=email,
        otp=second_code,
    )
    assert _latest_challenge(otp_factory, email).status == "VERIFIED"


def test_verified_registration_otp_cannot_be_reused(
    otp_factory: sessionmaker[Session],
    otp_settings: Settings,
):
    email = f"{uuid4()}@otp-reuse.test"
    sender = RecordingEmailSender()
    request_registration_otp(
        otp_factory,
        settings=otp_settings,
        sender=sender,
        email=email,
    )
    otp = sender.otp_codes[-1]

    verify_registration_otp(
        otp_factory,
        settings=otp_settings,
        email=email,
        otp=otp,
    )
    with pytest.raises(OtpInvalid):
        verify_registration_otp(
            otp_factory,
            settings=otp_settings,
            email=email,
            otp=otp,
        )

    challenge = _latest_challenge(otp_factory, email)
    assert challenge.status == "VERIFIED"
    assert challenge.consumed_at is None


def test_registration_otp_does_not_use_or_invalidate_invitation_purpose(
    otp_factory: sessionmaker[Session],
    otp_settings: Settings,
):
    email = f"{uuid4()}@otp-purpose.test"
    now = datetime.now(timezone.utc)
    invitation_challenge_id = uuid4()
    with otp_factory.begin() as session:
        session.add(
            RegistrationOtpChallenge(
                id=invitation_challenge_id,
                email_normalized=email,
                purpose="INVITATION_ACCEPTANCE",
                verifier_hash="0" * 64,
                verifier_key_version=1,
                status="PENDING",
                failed_attempts=0,
                resend_count=0,
                last_sent_at=now,
                expires_at=now + timedelta(seconds=300),
                created_at=now,
                updated_at=now,
            )
        )

    sender = RecordingEmailSender()
    request_registration_otp(
        otp_factory,
        settings=otp_settings,
        sender=sender,
        email=email,
    )

    invitation_challenge = _latest_challenge(
        otp_factory,
        email,
        purpose="INVITATION_ACCEPTANCE",
    )
    registration_challenge = _latest_challenge(otp_factory, email)
    assert invitation_challenge.status == "PENDING"
    assert registration_challenge.status == "PENDING"

    verify_registration_otp(
        otp_factory,
        settings=otp_settings,
        email=email,
        otp=sender.otp_codes[-1],
    )
    assert (
        _latest_challenge(
            otp_factory,
            email,
            purpose="INVITATION_ACCEPTANCE",
        ).status
        == "PENDING"
    )


def test_concurrent_verification_of_same_otp_succeeds_once(
    otp_factory: sessionmaker[Session],
    otp_settings: Settings,
):
    email = f"{uuid4()}@otp-concurrent-verify.test"
    sender = RecordingEmailSender()
    request_registration_otp(
        otp_factory,
        settings=otp_settings,
        sender=sender,
        email=email,
    )
    otp = sender.otp_codes[-1]
    barrier = Barrier(8)

    def verify() -> str:
        barrier.wait(timeout=10)
        try:
            verify_registration_otp(
                otp_factory,
                settings=otp_settings,
                email=email,
                otp=otp,
            )
        except OtpInvalid:
            return "invalid"
        except Exception as exc:  # pragma: no cover - diagnostic path
            return type(exc).__name__
        return "verified"

    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(executor.map(lambda _: verify(), range(8)))

    assert results.count("verified") == 1
    assert results.count("invalid") == 7
    assert _latest_challenge(otp_factory, email).status == "VERIFIED"


def test_concurrent_request_and_verify_keeps_one_valid_pending_otp(
    otp_factory: sessionmaker[Session],
    otp_settings: Settings,
    monkeypatch,
):
    email = f"{uuid4()}@otp-concurrent-request.test"
    sender = RecordingEmailSender()
    monkeypatch.setattr(
        account_registration,
        "randbelow",
        _deterministic_otp_source("1111111122222222"),
    )

    request_registration_otp(
        otp_factory,
        settings=otp_settings,
        sender=sender,
        email=email,
    )
    first_code = sender.otp_codes[-1]
    first_challenge = _latest_challenge(otp_factory, email)
    _set_challenge_values(
        otp_factory,
        first_challenge.id,
        last_sent_at=datetime.now(timezone.utc)
        - timedelta(
            seconds=otp_settings.registration_otp_resend_cooldown_seconds + 5
        ),
    )
    barrier = Barrier(2)

    def verify_first_code() -> str:
        barrier.wait(timeout=10)
        try:
            verify_registration_otp(
                otp_factory,
                settings=otp_settings,
                email=email,
                otp=first_code,
            )
        except OtpInvalid:
            return "invalid"
        except Exception as exc:  # pragma: no cover - diagnostic path
            return type(exc).__name__
        return "verified"

    def request_new_code() -> str:
        barrier.wait(timeout=10)
        try:
            request_registration_otp(
                otp_factory,
                settings=otp_settings,
                sender=sender,
                email=email,
            )
        except Exception as exc:  # pragma: no cover - diagnostic path
            return type(exc).__name__
        return "requested"

    with ThreadPoolExecutor(max_workers=2) as executor:
        verify_future = executor.submit(verify_first_code)
        request_future = executor.submit(request_new_code)
        verify_result = verify_future.result(timeout=30)
        request_result = request_future.result(timeout=30)

    assert request_result == "requested"
    assert verify_result in {"verified", "invalid"}
    assert len(sender.otp_codes) == 2
    second_code = sender.otp_codes[-1]
    assert first_code != second_code

    with otp_factory() as session:
        first_status = session.get(
            RegistrationOtpChallenge,
            first_challenge.id,
        ).status
        pending = session.scalars(
            select(RegistrationOtpChallenge).where(
                RegistrationOtpChallenge.email_normalized == email,
                RegistrationOtpChallenge.purpose == "REGISTRATION",
                RegistrationOtpChallenge.status == "PENDING",
            )
        ).all()
    assert first_status in {"VERIFIED", "INVALIDATED"}
    assert len(pending) == 1

    with pytest.raises(OtpInvalid):
        verify_registration_otp(
            otp_factory,
            settings=otp_settings,
            email=email,
            otp=first_code,
        )

    verify_registration_otp(
        otp_factory,
        settings=otp_settings,
        email=email,
        otp=second_code,
    )


def _api_client(
    monkeypatch,
    factory: sessionmaker[Session],
    settings: Settings,
    sender: RecordingEmailSender,
) -> TestClient:
    monkeypatch.setattr(database_session, "SessionLocal", factory)
    monkeypatch.setattr(
        account_registration_api,
        "_sender",
        lambda _: sender,
    )
    app.dependency_overrides[get_settings] = lambda: settings
    return TestClient(app)


def test_verify_endpoint_returns_verified_before_expiry(
    otp_factory: sessionmaker[Session],
    otp_settings: Settings,
    monkeypatch,
):
    email = f"{uuid4()}@otp-api-valid.example.com"
    sender = RecordingEmailSender()
    client = _api_client(monkeypatch, otp_factory, otp_settings, sender)
    headers = {"CF-Connecting-IP": "198.51.100.30"}
    try:
        response = client.post(
            "/api/v1/registration/otp/request",
            json={"email": email},
            headers=headers,
        )
        assert response.status_code == 202

        otp = sender.otp_codes[-1]
        response = client.post(
            "/api/v1/registration/otp/verify",
            json={"email": email, "otp": otp},
            headers=headers,
        )
        assert response.status_code == 200
        assert response.json() == {"status": "VERIFIED"}

        response = client.post(
            "/api/v1/registration/otp/verify",
            json={"email": email, "otp": otp},
            headers=headers,
        )
        assert response.status_code == 422
        assert response.json() == {"detail": "Invalid verification code"}
    finally:
        app.dependency_overrides.pop(get_settings, None)


def test_verify_endpoint_returns_gone_for_expired_otp(
    otp_factory: sessionmaker[Session],
    otp_settings: Settings,
    monkeypatch,
):
    email = f"{uuid4()}@otp-api-expired.example.com"
    sender = RecordingEmailSender()
    client = _api_client(monkeypatch, otp_factory, otp_settings, sender)
    headers = {"CF-Connecting-IP": "198.51.100.31"}
    try:
        response = client.post(
            "/api/v1/registration/otp/request",
            json={"email": email},
            headers=headers,
        )
        assert response.status_code == 202

        challenge = _latest_challenge(otp_factory, email)
        created_at = datetime.now(timezone.utc) - timedelta(seconds=301)
        _set_challenge_values(
            otp_factory,
            challenge.id,
            created_at=created_at,
            expires_at=created_at + timedelta(seconds=300),
        )
        response = client.post(
            "/api/v1/registration/otp/verify",
            json={"email": email, "otp": sender.otp_codes[-1]},
            headers=headers,
        )
        assert response.status_code == 410
        assert response.json() == {"detail": "Verification code has expired"}
        assert _latest_challenge(otp_factory, email).status == "EXPIRED"
    finally:
        app.dependency_overrides.pop(get_settings, None)
