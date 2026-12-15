from __future__ import annotations

from datetime import datetime, timedelta, timezone
from hashlib import sha256
import hmac
from secrets import randbelow
from uuid import UUID, uuid4

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert as postgresql_insert
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.db.models.auth import (
    OtpIdentifierLimit,
    OtpVerificationGrant,
    RegistrationOtpChallenge,
)
from app.db.models.audit import ActivityLog
from app.db.models.identity import PersonalWorkspace, TeamWorkspace, User, WorkspaceAdminScope, WorkspaceMember
from app.db.models.invitations import UserInvitation, UserInvitationScope
from app.services.authentication import normalize_email, provision_user
from app.services.email import EmailDeliveryError, EmailSender
from app.services.passwords import hash_password

SessionFactory = object


class RegistrationError(Exception):
    pass


class OtpInvalid(RegistrationError):
    pass


class OtpExpired(RegistrationError):
    pass


class OtpAttemptLimit(RegistrationError):
    pass


class OtpResendCooldown(RegistrationError):
    pass


class DuplicateAccount(RegistrationError):
    pass


class InvitationError(Exception):
    pass


class InvitationNotFound(InvitationError):
    pass


class InvitationUnauthorized(InvitationError):
    pass


class InvitationInvalid(InvitationError):
    pass


def _otp_verifier(
    settings: Settings,
    challenge_id: UUID,
    email: str,
    purpose: str,
    otp: str,
) -> str:
    normalized = normalize_email(email)
    pepper = settings.otp_verifier_pepper.strip()
    if len(pepper) < 32:
        raise RuntimeError("OTP_VERIFIER_PEPPER is not configured safely")
    payload = f"{challenge_id}:{normalized}:{purpose}:{otp}".encode("utf-8")
    return hmac.new(pepper.encode("utf-8"), payload, sha256).hexdigest()


def _identifier_hash(identifier_type: str, action_type: str, value: str) -> str:
    normalized = value.strip().lower()
    return sha256(
        f"{identifier_type}:{action_type}:{normalized}".encode("utf-8")
    ).hexdigest()


OTP_EMAIL_LIMIT = 10
OTP_IP_LIMIT = 20
OTP_LIMIT_WINDOW = timedelta(minutes=15)
OTP_LIMIT_BLOCK = timedelta(minutes=15)


def _ensure_identifier_limit_row(
    session: Session,
    *,
    identifier_hash: str,
    identifier_type: str,
    action_type: str,
    now: datetime,
) -> None:
    statement = (
        postgresql_insert(OtpIdentifierLimit)
        .values(
            identifier_hash=identifier_hash,
            identifier_type=identifier_type,
            action_type=action_type,
            window_started_at=now,
            request_count=0,
            verification_count=0,
            updated_at=now,
        )
        .on_conflict_do_nothing(index_elements=[OtpIdentifierLimit.identifier_hash])
    )
    session.execute(statement)


def _consume_identifier_limit(
    session: Session,
    *,
    identifier_type: str,
    identifier_value: str,
    action_type: str,
    now: datetime,
    limit: int,
) -> bool:
    identifier_hash = _identifier_hash(
        identifier_type,
        action_type,
        identifier_value,
    )
    _ensure_identifier_limit_row(
        session,
        identifier_hash=identifier_hash,
        identifier_type=identifier_type,
        action_type=action_type,
        now=now,
    )
    row = session.scalar(
        select(OtpIdentifierLimit)
        .where(OtpIdentifierLimit.identifier_hash == identifier_hash)
        .with_for_update()
    )
    if row is None:
        raise RuntimeError("OTP identifier limit row is unavailable")
    if row.blocked_until is not None and row.blocked_until > now:
        return False
    if row.blocked_until is not None and row.blocked_until <= now:
        row.blocked_until = None
        row.window_started_at = now
        row.request_count = 0
        row.verification_count = 0
    if now - row.window_started_at >= OTP_LIMIT_WINDOW:
        row.window_started_at = now
        row.request_count = 0
        row.verification_count = 0
    if action_type == "REQUEST":
        row.request_count += 1
        if row.request_count > limit:
            row.blocked_until = now + OTP_LIMIT_BLOCK
            row.updated_at = now
            return False
    else:
        row.verification_count += 1
        if row.verification_count > limit:
            row.blocked_until = now + OTP_LIMIT_BLOCK
            row.updated_at = now
            return False
    row.updated_at = now
    return True


def _consume_otp_limits(
    session: Session,
    *,
    email_normalized: str,
    source_ip: str | None,
    action_type: str,
    now: datetime,
) -> bool:
    if not _consume_identifier_limit(
        session,
        identifier_type="EMAIL",
        identifier_value=email_normalized,
        action_type=action_type,
        now=now,
        limit=OTP_EMAIL_LIMIT,
    ):
        return False
    if source_ip and not _consume_identifier_limit(
        session,
        identifier_type="IP",
        identifier_value=source_ip,
        action_type=action_type,
        now=now,
        limit=OTP_IP_LIMIT,
    ):
        return False
    return True


def request_registration_otp(
    session_factory,
    *,
    settings: Settings,
    sender: EmailSender,
    email: str,
    source_ip: str | None = None,
) -> None:
    normalized = normalize_email(email)
    now = datetime.now(timezone.utc)
    digits = settings.registration_otp_digits
    otp = "".join(str(randbelow(10)) for _ in range(digits))

    with session_factory() as session:
        try:
            if not _consume_otp_limits(
                session,
                email_normalized=normalized,
                source_ip=source_ip,
                action_type="REQUEST",
                now=now,
            ):
                session.commit()
                raise OtpAttemptLimit("Rate limit has been reached")
            active = session.scalars(
                select(RegistrationOtpChallenge)
                .where(
                    RegistrationOtpChallenge.email_normalized == normalized,
                    RegistrationOtpChallenge.purpose == "REGISTRATION",
                    RegistrationOtpChallenge.status == "PENDING",
                )
                .order_by(RegistrationOtpChallenge.created_at.desc())
                .with_for_update()
            ).first()
            issued_at = datetime.now(timezone.utc)
            if active is not None:
                if active.last_sent_at + timedelta(
                    seconds=settings.registration_otp_resend_cooldown_seconds
                ) > issued_at:
                    session.commit()
                    raise OtpResendCooldown(
                        "Please wait before requesting another verification code"
                    )
                active.status = "INVALIDATED"
                active.invalidated_at = issued_at
                active.updated_at = issued_at

            challenge_id = uuid4()
            challenge = RegistrationOtpChallenge(
                id=challenge_id,
                email_normalized=normalized,
                purpose="REGISTRATION",
                verifier_hash=_otp_verifier(
                    settings,
                    challenge_id,
                    normalized,
                    "REGISTRATION",
                    otp,
                ),
                verifier_key_version=1,
                status="PENDING",
                failed_attempts=0,
                resend_count=1 if active is None else active.resend_count + 1,
                last_sent_at=issued_at,
                expires_at=issued_at
                + timedelta(
                    seconds=settings.registration_otp_expiration_seconds
                ),
                created_at=issued_at,
                updated_at=issued_at,
            )
            session.add(challenge)
            session.commit()
        except Exception:
            session.rollback()
            raise

    try:
        sender.send_otp(
            email=normalized,
            otp=otp,
            purpose="REGISTRATION",
        )
    except EmailDeliveryError:
        raise
    except Exception as exc:
        raise EmailDeliveryError("Email delivery is unavailable") from exc


def verify_registration_otp(
    session_factory,
    *,
    settings: Settings,
    email: str,
    otp: str,
    source_ip: str | None = None,
) -> None:
    normalized = normalize_email(email)
    now = datetime.now(timezone.utc)
    with session_factory() as session:
        try:
            if not _consume_otp_limits(
                session,
                email_normalized=normalized,
                source_ip=source_ip,
                action_type="VERIFY",
                now=now,
            ):
                session.commit()
                raise OtpAttemptLimit("Rate limit has been reached")
            challenge = session.scalars(
                select(RegistrationOtpChallenge)
                .where(
                    RegistrationOtpChallenge.email_normalized == normalized,
                    RegistrationOtpChallenge.purpose == "REGISTRATION",
                    RegistrationOtpChallenge.status == "PENDING",
                )
                .order_by(RegistrationOtpChallenge.created_at.desc())
                .with_for_update()
            ).first()
            if challenge is None:
                session.commit()
                raise OtpInvalid("Invalid verification code")
            checked_at = datetime.now(timezone.utc)
            if challenge.expires_at <= checked_at:
                challenge.status = "EXPIRED"
                challenge.updated_at = checked_at
                session.commit()
                raise OtpExpired("Verification code has expired")
            if challenge.failed_attempts >= settings.registration_otp_max_attempts:
                challenge.status = "INVALIDATED"
                challenge.invalidated_at = checked_at
                challenge.updated_at = checked_at
                session.commit()
                raise OtpAttemptLimit("Verification attempt limit reached")

            if challenge.purpose != "REGISTRATION":
                session.commit()
                raise OtpInvalid("Invalid verification purpose")
            if challenge.verifier_key_version != 1:
                challenge.status = "INVALIDATED"
                challenge.invalidated_at = checked_at
                challenge.updated_at = checked_at
                session.commit()
                raise OtpInvalid("Verification key is no longer valid")
            candidate = _otp_verifier(
                settings,
                challenge.id,
                normalized,
                "REGISTRATION",
                otp,
            )
            if not hmac.compare_digest(candidate, challenge.verifier_hash):
                challenge.failed_attempts += 1
                challenge.updated_at = checked_at
                if challenge.failed_attempts >= settings.registration_otp_max_attempts:
                    challenge.status = "INVALIDATED"
                    challenge.invalidated_at = checked_at
                session.commit()
                raise OtpInvalid("Invalid verification code")

            challenge.status = "VERIFIED"
            challenge.verified_at = checked_at
            challenge.updated_at = checked_at
            session.commit()
        except Exception:
            session.rollback()
            raise


def request_invitation_otp(
    session_factory,
    *,
    settings: Settings,
    sender: EmailSender,
    email: str,
    source_ip: str | None = None,
) -> None:
    normalized = normalize_email(email)
    now = datetime.now(timezone.utc)
    digits = settings.registration_otp_digits
    otp = "".join(str(randbelow(10)) for _ in range(digits))

    with session_factory() as session:
        try:
            if not _consume_otp_limits(
                session,
                email_normalized=normalized,
                source_ip=source_ip,
                action_type="REQUEST",
                now=now,
            ):
                session.commit()
                raise OtpAttemptLimit("Rate limit has been reached")
            invitation = session.scalar(
                select(UserInvitation).where(
                    UserInvitation.email_normalized == normalized,
                    UserInvitation.status == "PENDING",
                    UserInvitation.expires_at > now,
                ).with_for_update()
            )
            if invitation is None:
                session.commit()
                return
            active = session.scalar(
                select(RegistrationOtpChallenge)
                .where(
                    RegistrationOtpChallenge.email_normalized == normalized,
                    RegistrationOtpChallenge.purpose == "INVITATION_ACCEPTANCE",
                    RegistrationOtpChallenge.status == "PENDING",
                )
                .order_by(RegistrationOtpChallenge.created_at.desc())
                .with_for_update()
            )
            issued_at = datetime.now(timezone.utc)
            if active is not None:
                if active.last_sent_at + timedelta(
                    seconds=settings.registration_otp_resend_cooldown_seconds
                ) > issued_at:
                    session.commit()
                    raise OtpResendCooldown(
                        "Please wait before requesting another verification code"
                    )
                active.status = "INVALIDATED"
                active.invalidated_at = issued_at
                active.updated_at = issued_at
            challenge_id = uuid4()
            challenge = RegistrationOtpChallenge(
                id=challenge_id,
                email_normalized=normalized,
                purpose="INVITATION_ACCEPTANCE",
                verifier_hash=_otp_verifier(
                    settings,
                    challenge_id,
                    normalized,
                    "INVITATION_ACCEPTANCE",
                    otp,
                ),
                verifier_key_version=1,
                status="PENDING",
                failed_attempts=0,
                resend_count=1 if active is None else active.resend_count + 1,
                last_sent_at=issued_at,
                expires_at=issued_at
                + timedelta(
                    seconds=settings.registration_otp_expiration_seconds
                ),
                created_at=issued_at,
                updated_at=issued_at,
            )
            session.add(challenge)
            session.commit()
        except Exception:
            session.rollback()
            raise
    try:
        sender.send_otp(
            email=normalized,
            otp=otp,
            purpose="INVITATION_ACCEPTANCE",
        )
    except EmailDeliveryError:
        raise
    except Exception as exc:
        raise EmailDeliveryError("Email delivery is unavailable") from exc


def verify_invitation_otp(
    session_factory,
    *,
    settings: Settings,
    email: str,
    otp: str,
    source_ip: str | None = None,
) -> UUID:
    normalized = normalize_email(email)
    now = datetime.now(timezone.utc)
    grant_id = uuid4()
    with session_factory() as session:
        try:
            if not _consume_otp_limits(
                session,
                email_normalized=normalized,
                source_ip=source_ip,
                action_type="VERIFY",
                now=now,
            ):
                session.commit()
                raise OtpAttemptLimit("Rate limit has been reached")
            challenge = session.scalar(
                select(RegistrationOtpChallenge)
                .where(
                    RegistrationOtpChallenge.email_normalized == normalized,
                    RegistrationOtpChallenge.purpose == "INVITATION_ACCEPTANCE",
                    RegistrationOtpChallenge.status == "PENDING",
                )
                .order_by(RegistrationOtpChallenge.created_at.desc())
                .with_for_update()
            )
            if challenge is None:
                session.commit()
                raise OtpInvalid("Invalid verification code")
            checked_at = datetime.now(timezone.utc)
            if challenge.expires_at <= checked_at:
                challenge.status = "EXPIRED"
                challenge.updated_at = checked_at
                session.commit()
                raise OtpExpired("Verification code has expired")
            if challenge.failed_attempts >= settings.registration_otp_max_attempts:
                challenge.status = "INVALIDATED"
                challenge.invalidated_at = checked_at
                challenge.updated_at = checked_at
                session.commit()
                raise OtpAttemptLimit("Verification attempt limit reached")
            if challenge.verifier_key_version != 1:
                challenge.status = "INVALIDATED"
                challenge.invalidated_at = checked_at
                challenge.updated_at = checked_at
                session.commit()
                raise OtpInvalid("Verification key is no longer valid")
            candidate = _otp_verifier(
                settings,
                challenge.id,
                normalized,
                "INVITATION_ACCEPTANCE",
                otp,
            )
            if not hmac.compare_digest(candidate, challenge.verifier_hash):
                challenge.failed_attempts += 1
                challenge.updated_at = checked_at
                if challenge.failed_attempts >= settings.registration_otp_max_attempts:
                    challenge.status = "INVALIDATED"
                    challenge.invalidated_at = checked_at
                session.commit()
                raise OtpInvalid("Invalid verification code")
            challenge.status = "VERIFIED"
            challenge.verified_at = checked_at
            challenge.updated_at = checked_at
            grant = OtpVerificationGrant(
                id=grant_id,
                challenge_id=challenge.id,
                email_normalized=normalized,
                purpose="INVITATION_ACCEPTANCE",
                expires_at=checked_at + timedelta(minutes=10),
                created_at=checked_at,
            )
            session.add(grant)
            session.commit()
        except Exception:
            session.rollback()
            raise
    return grant_id


def register_personal_account(
    session_factory,
    *,
    settings: Settings,
    email: str,
    otp: str,
    password: str,
) -> UUID:
    normalized = normalize_email(email)
    verify_registration_otp(
        session_factory,
        settings=settings,
        email=normalized,
        otp=otp,
    )
    user_id = uuid4()
    workspace_id = uuid4()

    with session_factory() as session:
        with session.begin():
            challenge = session.scalars(
                select(RegistrationOtpChallenge)
                .where(
                    RegistrationOtpChallenge.email_normalized == normalized,
                    RegistrationOtpChallenge.purpose == "REGISTRATION",
                    RegistrationOtpChallenge.status == "VERIFIED",
                )
                .order_by(RegistrationOtpChallenge.created_at.desc())
                .with_for_update()
            ).first()
            if challenge is None:
                raise OtpInvalid("Email verification is required")
            consumed_at = datetime.now(timezone.utc)
            if challenge.expires_at <= consumed_at:
                raise OtpExpired("Verification code has expired")
            existing = session.scalar(
                select(User.id).where(User.email == normalized)
            )
            if existing is not None:
                raise DuplicateAccount("A user with this email already exists")
            if len(password) < 12:
                raise RegistrationError("Password policy is not met")

            user = User(
                id=user_id,
                email=normalized,
                password_hash=hash_password(password),
                global_role="PERSONAL",
                account_status="ACTIVE",
                revision=1,
            )
            session.add(user)
            session.flush()

            personal_workspace = PersonalWorkspace(
                id=workspace_id,
                owner_user_id=user_id,
                revision=1,
            )
            session.add(personal_workspace)
            session.flush()

            challenge.status = "CONSUMED"
            challenge.consumed_at = consumed_at
            challenge.updated_at = consumed_at

            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=user_id,
                    workspace_id=workspace_id,
                    target_entity_type="user",
                    target_entity_id=user_id,
                    action_type="PUBLIC_REGISTRATION_COMPLETED",
                    correlation_id=challenge.id,
                    source="API",
                    resulting_state={
                        "global_role": "PERSONAL",
                        "account_status": "ACTIVE",
                        "personal_workspace_id": str(workspace_id),
                    },
                )
            )
    return user_id


def create_invitation(
    session_factory,
    *,
    settings: Settings,
    sender: EmailSender,
    invited_by_user_id: UUID,
    email: str,
    invitation_type: str,
    team_workspace_ids: list[UUID],
) -> UUID:
    normalized = normalize_email(email)
    now = datetime.now(timezone.utc)
    if invitation_type not in {"MANAGER", "SPV", "STAFF"}:
        raise InvitationInvalid("Invitation type is not valid")
    if not team_workspace_ids:
        raise InvitationInvalid("At least one Team Workspace scope is required")

    invitation_id = uuid4()
    with session_factory() as session:
        with session.begin():
            inviter = session.get(User, invited_by_user_id)
            if inviter is None or inviter.account_status != "ACTIVE":
                raise InvitationUnauthorized("Inviter is not authorized")

            if invitation_type == "MANAGER":
                inviter_position = "OWNER"
                workspace_access_role = "ADMIN"
            elif invitation_type == "SPV":
                inviter_position = "MANAGER"
                workspace_access_role = "ADMIN"
            else:
                inviter_position = "SPV"
                workspace_access_role = "MEMBER"
            global_role = "MEMBER"

            scopes: list[TeamWorkspace] = []
            for workspace_id in dict.fromkeys(team_workspace_ids):
                workspace = session.get(TeamWorkspace, workspace_id)
                if (
                    workspace is None
                    or workspace.deleted_at is not None
                    or workspace.status not in {"ACTIVE"}
                ):
                    raise InvitationInvalid("Workspace is not active")
                membership = session.scalar(
                    select(WorkspaceMember).where(
                        WorkspaceMember.workspace_id == workspace_id,
                        WorkspaceMember.user_id == invited_by_user_id,
                        WorkspaceMember.status == "ACTIVE",
                        WorkspaceMember.organization_position == inviter_position,
                    )
                )
                if membership is None:
                    raise InvitationUnauthorized(
                        "The inviter does not hold the required organization position"
                    )
                if invitation_type == "MANAGER":
                    workspace_owner = session.get(TeamWorkspace, workspace_id)
                    if (
                        workspace_owner is None
                        or workspace_owner.owner_user_id != invited_by_user_id
                    ):
                        raise InvitationUnauthorized(
                            "Only the active workspace owner can invite Manager"
                        )
                scopes.append(workspace)

            existing = session.scalars(
                select(UserInvitation)
                .where(
                    UserInvitation.email_normalized == normalized,
                    UserInvitation.status == "PENDING",
                    UserInvitation.invitation_type == invitation_type,
                )
                .with_for_update()
            ).first()
            if existing is not None:
                raise InvitationInvalid(
                    "A pending invitation already exists"
                )

            invitation = UserInvitation(
                id=invitation_id,
                email_normalized=normalized,
                invitation_type=invitation_type,
                global_role=global_role,
                workspace_role=workspace_access_role,
                inviter_organization_position=inviter_position,
                target_organization_position=invitation_type,
                supervisor_user_id=invited_by_user_id,
                team_workspace_id=scopes[0].id,
                invited_by_user_id=invited_by_user_id,
                status="PENDING",
                expires_at=now + timedelta(
                    seconds=settings.invitation_expiration_seconds
                ),
                resend_count=0,
                last_sent_at=now,
                created_at=now,
                updated_at=now,
            )
            session.add(invitation)
            session.flush()
            for workspace in scopes:
                session.add(
                    UserInvitationScope(
                        invitation_id=invitation_id,
                        team_workspace_id=workspace.id,
                    )
                )
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=invited_by_user_id,
                    workspace_id=scopes[0].id,
                    target_entity_type="user_invitation",
                    target_entity_id=invitation_id,
                    action_type="USER_INVITATION_CREATED",
                    correlation_id=invitation_id,
                    source="API",
                    resulting_state={
                        "invitation_type": invitation_type,
                        "global_role": global_role,
                        "workspace_role": workspace_access_role,
                        "target_organization_position": invitation_type,
                        "supervisor_user_id": str(invited_by_user_id),
                        "status": "PENDING",
                        "workspace_ids": [
                            str(workspace.id) for workspace in scopes
                        ],
                    },
                )
            )

    try:
        sender.send_invitation(
            email=normalized,
            invitation_id=str(invitation_id),
        )
    except EmailDeliveryError:
        raise
    except Exception as exc:
        raise EmailDeliveryError("Email delivery is unavailable") from exc
    return invitation_id


def revoke_invitation(
    session_factory,
    *,
    revoked_by_user_id: UUID,
    invitation_id: UUID,
) -> None:
    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            revoker = session.get(User, revoked_by_user_id)
            invitation = session.get(UserInvitation, invitation_id)
            if revoker is None or invitation is None:
                raise InvitationNotFound("Invitation not found")
            if invitation.status != "PENDING":
                raise InvitationInvalid("Invitation is not pending")
            required_position = {
                "MANAGER": "OWNER",
                "SPV": "MANAGER",
                "STAFF": "SPV",
            }.get(invitation.target_organization_position)
            membership = session.scalar(
                select(WorkspaceMember).where(
                    WorkspaceMember.workspace_id == invitation.team_workspace_id,
                    WorkspaceMember.user_id == revoked_by_user_id,
                    WorkspaceMember.status == "ACTIVE",
                    WorkspaceMember.organization_position == required_position,
                )
            )
            if membership is None:
                raise InvitationUnauthorized("Inviter is not authorized")

            invitation.status = "REVOKED"
            invitation.revoked_by_user_id = revoked_by_user_id
            invitation.revoked_at = now
            invitation.updated_at = now
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=revoked_by_user_id,
                    workspace_id=invitation.team_workspace_id,
                    target_entity_type="user_invitation",
                    target_entity_id=invitation.id,
                    action_type="USER_INVITATION_REVOKED",
                    correlation_id=invitation.id,
                    source="API",
                    resulting_state={"status": "REVOKED"},
                )
            )


def accept_invitation(
    session_factory,
    *,
    invitation_id: UUID,
    email: str,
    password: str | None,
    accepted_by_user_id: UUID | None,
    grant_id: UUID | None = None,
) -> UUID:
    normalized = normalize_email(email)
    now = datetime.now(timezone.utc)

    with session_factory() as session:
        with session.begin():
            invitation = session.get(UserInvitation, invitation_id)
            if invitation is None:
                raise InvitationNotFound("Invitation not found")
            if invitation.status != "PENDING":
                raise InvitationInvalid("Invitation is not pending")
            if invitation.expires_at <= now:
                invitation.status = "EXPIRED"
                invitation.updated_at = now
                raise InvitationInvalid("Invitation has expired")
            if invitation.email_normalized != normalized:
                raise InvitationInvalid("Invitation email does not match")

            user = session.scalar(
                select(User).where(User.email == normalized)
            )
            if user is None:
                if accepted_by_user_id is not None:
                    raise InvitationUnauthorized(
                        "A different authenticated identity cannot accept this invitation"
                    )
                if password is None or grant_id is None:
                    raise InvitationInvalid(
                        "A verified invitation grant and password are required"
                    )
                grant = session.scalar(
                    select(OtpVerificationGrant)
                    .where(
                        OtpVerificationGrant.id == grant_id,
                        OtpVerificationGrant.email_normalized == normalized,
                        OtpVerificationGrant.purpose == "INVITATION_ACCEPTANCE",
                        OtpVerificationGrant.used_at.is_(None),
                        OtpVerificationGrant.expires_at > now,
                    )
                    .order_by(OtpVerificationGrant.created_at.desc())
                    .with_for_update()
                )
                if grant is None:
                    raise InvitationInvalid("Invitation verification grant is required")
                grant.used_at = now
                if len(password) < 12:
                    raise InvitationInvalid("Password policy is not met")
                user_id = uuid4()
                user = User(
                    id=user_id,
                    email=normalized,
                    password_hash=hash_password(password),
                    global_role=invitation.global_role,
                    account_status="ACTIVE",
                    revision=1,
                )
                session.add(user)
                session.flush()
                personal_workspace = PersonalWorkspace(
                    id=uuid4(),
                    owner_user_id=user.id,
                    revision=1,
                )
                session.add(personal_workspace)
                session.flush()
            else:
                if accepted_by_user_id is None:
                    raise InvitationUnauthorized(
                        "Authenticated identity is required"
                    )
                if accepted_by_user_id != user.id:
                    raise InvitationUnauthorized("Invitation belongs to another account")
                if user.account_status != "ACTIVE" or user.deleted_at is not None:
                    raise InvitationUnauthorized("Account is not active")

            scope_ids = [
                row.team_workspace_id
                for row in session.scalars(
                    select(UserInvitationScope).where(
                        UserInvitationScope.invitation_id == invitation.id
                    )
                ).all()
            ]
            target_position = (
                invitation.target_organization_position
                or ("SPV" if invitation.invitation_type == "SPV"
                    else "STAFF")
            )
            if target_position not in {"MANAGER", "SPV", "STAFF"}:
                raise InvitationInvalid("Organization position is not valid")
            access_role = "ADMIN" if target_position in {"MANAGER", "SPV"} else "MEMBER"
            supervisor_id = (
                invitation.supervisor_user_id
                or invitation.invited_by_user_id
            )
            for workspace_id in scope_ids:
                workspace = session.get(TeamWorkspace, workspace_id)
                if (
                    workspace is None
                    or workspace.deleted_at is not None
                    or workspace.status != "ACTIVE"
                ):
                    raise InvitationInvalid("Workspace is not active")

                required_supervisor_position = {
                    "MANAGER": "OWNER",
                    "SPV": "MANAGER",
                    "STAFF": "SPV",
                }[target_position]
                supervisor_membership = session.scalar(
                    select(WorkspaceMember).where(
                        WorkspaceMember.workspace_id == workspace_id,
                        WorkspaceMember.user_id == supervisor_id,
                        WorkspaceMember.status == "ACTIVE",
                        WorkspaceMember.organization_position
                        == required_supervisor_position,
                    )
                )
                if supervisor_membership is None:
                    raise InvitationInvalid(
                        "Reporting supervisor is not active in this workspace"
                    )
                if target_position == "MANAGER":
                    if workspace.owner_user_id != supervisor_id:
                        raise InvitationInvalid(
                            "Manager supervisor must be the workspace owner"
                        )

                membership = session.scalar(
                    select(WorkspaceMember).where(
                        WorkspaceMember.workspace_id == workspace_id,
                        WorkspaceMember.user_id == user.id,
                    )
                )
                if membership is None:
                    session.add(
                        WorkspaceMember(
                            id=uuid4(),
                            workspace_id=workspace_id,
                            user_id=user.id,
                            workspace_role=access_role,
                            organization_position=target_position,
                            reports_to_user_id=supervisor_id,
                            status="ACTIVE",
                            status_changed_by=invitation.invited_by_user_id,
                            revision=1,
                        )
                    )
                elif membership.status == "ACTIVE":
                    if membership.organization_position not in {None, target_position}:
                        raise InvitationInvalid(
                            "Existing organization position conflicts with invitation"
                        )
                    membership.workspace_role = access_role
                    membership.organization_position = target_position
                    membership.reports_to_user_id = supervisor_id
                    membership.status_changed_by = invitation.invited_by_user_id
                    membership.status_changed_at = now
                    membership.updated_at = now
                    membership.revision += 1
                else:
                    raise InvitationInvalid(
                        "Existing membership cannot be silently reactivated"
                    )

                if target_position in {"MANAGER", "SPV"}:
                    scope = session.scalar(
                        select(WorkspaceAdminScope).where(
                            WorkspaceAdminScope.admin_user_id == user.id,
                            WorkspaceAdminScope.team_workspace_id == workspace_id,
                        )
                    )
                    if scope is None:
                        session.add(
                            WorkspaceAdminScope(
                                id=uuid4(),
                                admin_user_id=user.id,
                                team_workspace_id=workspace_id,
                                status="ACTIVE",
                                granted_by=invitation.invited_by_user_id,
                            )
                        )
                    elif scope.status != "ACTIVE":
                        scope.status = "ACTIVE"
                        scope.revoked_at = None
                        scope.revoked_by = None
                        scope.granted_by = invitation.invited_by_user_id
                        scope.granted_at = now

            invitation.status = "ACCEPTED"
            invitation.accepted_by_user_id = user.id
            invitation.accepted_at = now
            invitation.updated_at = now
            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=user.id,
                    workspace_id=invitation.team_workspace_id,
                    target_entity_type="user_invitation",
                    target_entity_id=invitation.id,
                    action_type="USER_INVITATION_ACCEPTED",
                    correlation_id=invitation.id,
                    source="API",
                    resulting_state={
                        "status": "ACCEPTED",
                        "invitation_type": invitation.invitation_type,
                        "user_id": str(user.id),
                        "global_role": user.global_role,
                    },
                )
            )
    return user.id


def resend_invitation(
    session_factory,
    *,
    settings: Settings,
    sender: EmailSender,
    requested_by_user_id: UUID,
    invitation_id: UUID,
) -> None:
    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            requester = session.get(User, requested_by_user_id)
            invitation = session.get(UserInvitation, invitation_id)
            if requester is None or invitation is None:
                raise InvitationNotFound("Invitation not found")
            if invitation.status != "PENDING":
                raise InvitationInvalid("Invitation is not pending")
            if invitation.expires_at <= now:
                invitation.status = "EXPIRED"
                invitation.updated_at = now
                raise InvitationInvalid("Invitation has expired")
            required_position = {
                "MANAGER": "OWNER",
                "SPV": "MANAGER",
                "STAFF": "SPV",
            }.get(invitation.target_organization_position)
            membership = session.scalar(
                select(WorkspaceMember).where(
                    WorkspaceMember.workspace_id == invitation.team_workspace_id,
                    WorkspaceMember.user_id == requested_by_user_id,
                    WorkspaceMember.status == "ACTIVE",
                    WorkspaceMember.organization_position == required_position,
                )
            )
            if membership is None:
                raise InvitationUnauthorized("Inviter is not authorized")
            cooldown = timedelta(
                seconds=settings.registration_otp_resend_cooldown_seconds
            )
            if invitation.last_sent_at + cooldown > now:
                raise OtpResendCooldown(
                    "Please wait before resending the invitation"
                )
            invitation.resend_count += 1
            invitation.last_sent_at = now
            invitation.updated_at = now

    try:
        sender.send_invitation(
            email=invitation.email_normalized,
            invitation_id=str(invitation.id),
        )
    except EmailDeliveryError:
        raise
    except Exception as exc:
        raise EmailDeliveryError("Email delivery is unavailable") from exc
