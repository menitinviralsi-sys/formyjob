from uuid import uuid4

from app.core.config import Settings
from app.services.account_registration import _otp_verifier


def test_hmac_verifier_is_purpose_and_input_bound():
    settings = Settings(
        database_url="postgresql+psycopg://tuntas:test@127.0.0.1:5432/tuntas",
        app_env="test",
        otp_verifier_pepper="test-only-otp-pepper-at-least-32-characters",
    )
    challenge_id = uuid4()
    verifier = _otp_verifier(
        settings,
        challenge_id,
        "user@example.test",
        "REGISTRATION",
        "12345678",
    )
    assert len(verifier) == 64
    assert verifier == _otp_verifier(
        settings,
        challenge_id,
        "user@example.test",
        "REGISTRATION",
        "12345678",
    )
    assert verifier != _otp_verifier(
        settings,
        challenge_id,
        "user@example.test",
        "INVITATION_ACCEPTANCE",
        "12345678",
    )
    assert verifier != _otp_verifier(
        settings,
        uuid4(),
        "user@example.test",
        "REGISTRATION",
        "12345678",
    )
