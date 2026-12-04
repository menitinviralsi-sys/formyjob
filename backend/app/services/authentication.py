from __future__ import annotations

from datetime import datetime, timedelta, timezone
from hashlib import sha256
from secrets import token_urlsafe
from typing import Callable, Literal
from uuid import UUID, uuid4

from sqlalchemy import select, text, update
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.tokens import create_access_token
from app.db.models.auth import AuthLoginAttempt, AuthRefreshSession
from app.db.models.audit import ActivityLog
from app.db.models.identity import PersonalWorkspace, User
from app.services.passwords import hash_password, verify_password

SessionFactory = Callable[[], Session]


class InvalidCredentials(Exception):
    pass


class RefreshTokenInvalid(Exception):
    pass


class ProvisioningError(Exception):
    pass


class BootstrapError(ProvisioningError):
    pass


def normalize_email(email: str) -> str:
    return email.strip().lower()


def refresh_token_hash(refresh_token: str) -> str:
    return sha256(refresh_token.encode("utf-8")).hexdigest()


def login_identifier_hash(email: str) -> str:
    return sha256(normalize_email(email).encode("utf-8")).hexdigest()


def provision_user(
    session_factory: SessionFactory,
    *,
    email: str,
    password: str,
    global_role: Literal["ADMIN", "MEMBER", "PERSONAL"] = "PERSONAL",
) -> UUID:
    if global_role not in {"ADMIN", "MEMBER", "PERSONAL"}:
        raise ProvisioningError("Only non-Super Admin provisioning is supported here")
    normalized_email = normalize_email(email)
    if not password:
        raise ProvisioningError("Password is required")

    user_id = uuid4()
    workspace_id = uuid4()
    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            existing = session.scalar(select(User.id).where(User.email == normalized_email))
            if existing is not None:
                raise ProvisioningError("A user with this email already exists")

            user = User(
                id=user_id,
                email=normalized_email,
                password_hash=hash_password(password),
                global_role=global_role,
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

            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=user_id,
                    workspace_id=workspace_id,
                    target_entity_type="user",
                    target_entity_id=user_id,
                    action_type="USER_PROVISIONED",
                    source="SYSTEM",
                    resulting_state={
                        "global_role": global_role,
                        "account_status": "ACTIVE",
                        "personal_workspace_id": str(workspace_id),
                    },
                )
            )
            session.flush()
    return user_id


def bootstrap_super_admin(
    session_factory: SessionFactory,
    *,
    email: str,
    password: str,
) -> UUID:
    if not password:
        raise BootstrapError("Bootstrap password is required")
    normalized_email = normalize_email(email)

    with session_factory() as session:
        with session.begin():
            session.execute(
                text(
                    "SELECT pg_advisory_xact_lock("
                    "hashtext('tuntas-bootstrap-super-admin'))"
                )
            )
            existing_super_admin = session.scalar(
                select(User)
                .where(User.global_role == "SUPER_ADMIN")
                .order_by(User.created_at)
                .limit(1)
            )

            if existing_super_admin is not None:
                if normalize_email(existing_super_admin.email) != normalized_email:
                    raise BootstrapError("A SUPER_ADMIN bootstrap already exists")
                if existing_super_admin.account_status != "ACTIVE":
                    raise BootstrapError("Existing SUPER_ADMIN is not active")
                if not verify_password(existing_super_admin.password_hash, password):
                    raise BootstrapError("Existing SUPER_ADMIN credentials do not match")

                personal_workspace = session.scalar(
                    select(PersonalWorkspace).where(
                        PersonalWorkspace.owner_user_id == existing_super_admin.id
                    )
                )
                if personal_workspace is None:
                    personal_workspace = PersonalWorkspace(
                        id=uuid4(),
                        owner_user_id=existing_super_admin.id,
                        revision=1,
                    )
                    session.add(personal_workspace)
                    session.flush()
                    session.add(
                        ActivityLog(
                            id=uuid4(),
                            actor_user_id=existing_super_admin.id,
                            workspace_id=personal_workspace.id,
                            target_entity_type="personal_workspace",
                            target_entity_id=personal_workspace.id,
                            action_type="PERSONAL_WORKSPACE_PROVISIONED",
                            source="SYSTEM",
                            resulting_state={
                                "owner_user_id": str(existing_super_admin.id),
                                "account_status": "ACTIVE",
                            },
                        )
                    )
                    session.flush()
                return existing_super_admin.id

            existing_account = session.scalar(
                select(User).where(User.email == normalized_email)
            )
            if existing_account is not None:
                raise BootstrapError(
                    "Bootstrap cannot promote or replace an existing non-Super Admin account"
                )

            super_admin_id = uuid4()
            workspace_id = uuid4()
            super_admin = User(
                id=super_admin_id,
                email=normalized_email,
                password_hash=hash_password(password),
                global_role="SUPER_ADMIN",
                account_status="ACTIVE",
                revision=1,
            )
            session.add(super_admin)
            session.flush()

            personal_workspace = PersonalWorkspace(
                id=workspace_id,
                owner_user_id=super_admin_id,
                revision=1,
            )
            session.add(personal_workspace)
            session.flush()

            session.add(
                ActivityLog(
                    id=uuid4(),
                    actor_user_id=super_admin_id,
                    workspace_id=workspace_id,
                    target_entity_type="user",
                    target_entity_id=super_admin_id,
                    action_type="SUPER_ADMIN_BOOTSTRAPPED",
                    source="SYSTEM",
                    resulting_state={
                        "global_role": "SUPER_ADMIN",
                        "account_status": "ACTIVE",
                        "personal_workspace_id": str(workspace_id),
                    },
                )
            )
            session.flush()
            return super_admin_id


def login(
    session_factory: SessionFactory,
    settings: Settings,
    *,
    email: str,
    password: str,
) -> tuple[str, str, int]:
    normalized_email = normalize_email(email)
    identifier_hash = login_identifier_hash(normalized_email)
    now = datetime.now(timezone.utc)
    success_user: User | None = None
    session_id: UUID | None = None
    refresh_token: str | None = None
    login_failed = False

    with session_factory() as session:
        with session.begin():
            attempt = session.scalar(
                select(AuthLoginAttempt)
                .where(AuthLoginAttempt.identifier_hash == identifier_hash)
                .with_for_update()
            )
            if attempt is not None:
                if (
                    attempt.blocked_until is not None
                    and attempt.blocked_until > now
                ):
                    login_failed = True
                elif (
                    attempt.first_attempt_at
                    < now - timedelta(minutes=settings.login_attempt_window_minutes)
                ):
                    attempt.failed_attempts = 0
                    attempt.first_attempt_at = now
                    attempt.blocked_until = None

            if not login_failed:
                user = session.scalar(select(User).where(User.email == normalized_email))
                password_valid = verify_password(user.password_hash, password) if user else False
                if (
                    user is None
                    or user.account_status != "ACTIVE"
                    or user.deleted_at is not None
                    or not password_valid
                ):
                    login_failed = True
                    if attempt is None:
                        attempt = AuthLoginAttempt(
                            identifier_hash=identifier_hash,
                            failed_attempts=1,
                            first_attempt_at=now,
                            updated_at=now,
                        )
                        session.add(attempt)
                    else:
                        attempt.failed_attempts += 1
                        attempt.updated_at = now
                        if attempt.failed_attempts >= settings.login_max_attempts:
                            attempt.blocked_until = now + timedelta(
                                minutes=settings.login_lockout_minutes
                            )
                else:
                    if attempt is not None:
                        session.delete(attempt)

                    user.last_login_at = now
                    user.updated_at = now

                    refresh_token = token_urlsafe(48)
                    family_id = uuid4()
                    session_id = uuid4()
                    refresh_session = AuthRefreshSession(
                        id=session_id,
                        user_id=user.id,
                        token_hash=refresh_token_hash(refresh_token),
                        family_id=family_id,
                        issued_at=now,
                        expires_at=now + timedelta(days=settings.refresh_token_ttl_days),
                    )
                    session.add(refresh_session)
                    session.flush()

                    session.add(
                        ActivityLog(
                            id=uuid4(),
                            actor_user_id=user.id,
                            workspace_id=None,
                            target_entity_type="auth_session",
                            target_entity_id=session_id,
                            action_type="AUTH_LOGIN_SUCCEEDED",
                            source="API",
                            resulting_state={"session_status": "ACTIVE"},
                        )
                    )
                    success_user = user

    if login_failed:
        raise InvalidCredentials("Invalid email or password")

    if success_user is None or refresh_token is None:
        raise InvalidCredentials("Invalid email or password")
    access_token, expires_in = create_access_token(
        settings,
        user_id=success_user.id,
        email=success_user.email,
        global_role=success_user.global_role,
    )
    return access_token, refresh_token, expires_in


def refresh(
    session_factory: SessionFactory,
    settings: Settings,
    *,
    refresh_token: str,
) -> tuple[str, str, int]:
    incoming_hash = refresh_token_hash(refresh_token)
    now = datetime.now(timezone.utc)
    rotated_user: User | None = None
    new_refresh_token: str | None = None
    invalid_refresh = False

    with session_factory() as session:
        with session.begin():
            incoming = session.scalar(
                select(AuthRefreshSession)
                .where(AuthRefreshSession.token_hash == incoming_hash)
                .with_for_update()
            )
            if incoming is None:
                invalid_refresh = True
            elif incoming.revoked_at is not None:
                if incoming.revoked_reason == "ROTATED":
                    session.execute(
                        update(AuthRefreshSession)
                        .where(
                            AuthRefreshSession.family_id == incoming.family_id,
                            AuthRefreshSession.revoked_at.is_(None),
                        )
                        .values(
                            revoked_at=now,
                            revoked_reason="REUSE",
                        )
                    )
                invalid_refresh = True
            elif incoming.expires_at <= now:
                incoming.revoked_at = now
                incoming.revoked_reason = "REVOKED"
                invalid_refresh = True
            else:
                user = session.get(User, incoming.user_id)
                if (
                    user is None
                    or user.account_status != "ACTIVE"
                    or user.deleted_at is not None
                ):
                    incoming.revoked_at = now
                    incoming.revoked_reason = "ACCOUNT_REVOKED"
                    invalid_refresh = True
                else:
                    new_refresh_token = token_urlsafe(48)
                    new_session = AuthRefreshSession(
                        id=uuid4(),
                        user_id=user.id,
                        token_hash=refresh_token_hash(new_refresh_token),
                        family_id=incoming.family_id,
                        issued_at=now,
                        expires_at=now + timedelta(days=settings.refresh_token_ttl_days),
                    )
                    session.add(new_session)
                    session.flush()

                    incoming.revoked_at = now
                    incoming.rotated_at = now
                    incoming.replaced_by_session_id = new_session.id
                    incoming.revoked_reason = "ROTATED"

                    session.add(
                        ActivityLog(
                            id=uuid4(),
                            actor_user_id=user.id,
                            workspace_id=None,
                            target_entity_type="auth_session",
                            target_entity_id=new_session.id,
                            action_type="AUTH_REFRESH_ROTATED",
                            source="API",
                            resulting_state={
                                "session_status": "ACTIVE",
                                "family_id": str(incoming.family_id),
                            },
                        )
                    )
                    rotated_user = user

    if invalid_refresh:
        raise RefreshTokenInvalid("Invalid refresh session")
    if rotated_user is None or new_refresh_token is None:
        raise RefreshTokenInvalid("Invalid refresh session")
    access_token, expires_in = create_access_token(
        settings,
        user_id=rotated_user.id,
        email=rotated_user.email,
        global_role=rotated_user.global_role,
    )
    return access_token, new_refresh_token, expires_in


def logout(
    session_factory: SessionFactory,
    *,
    current_user_id: UUID,
    refresh_token: str,
) -> None:
    incoming_hash = refresh_token_hash(refresh_token)
    now = datetime.now(timezone.utc)
    with session_factory() as session:
        with session.begin():
            incoming = session.scalar(
                select(AuthRefreshSession)
                .where(
                    AuthRefreshSession.token_hash == incoming_hash,
                    AuthRefreshSession.user_id == current_user_id,
                )
                .with_for_update()
            )
            if incoming is None:
                return
            if incoming.revoked_at is None:
                incoming.revoked_at = now
                incoming.revoked_reason = "LOGOUT"
                session.add(
                    ActivityLog(
                        id=uuid4(),
                        actor_user_id=current_user_id,
                        workspace_id=None,
                        target_entity_type="auth_session",
                        target_entity_id=incoming.id,
                        action_type="AUTH_LOGOUT",
                        source="API",
                        resulting_state={"session_status": "REVOKED"},
                    )
                )
