from __future__ import annotations
from datetime import datetime, timezone

from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.core.config import Settings, get_settings
from app.core.tokens import InvalidAccessToken, verify_access_token
from app.db import session as database_session
from app.db.models.identity import User, WorkspaceAdminScope, WorkspaceMember
from app.db.models.invitations import UserInvitation
from app.db.models.auth import OtpVerificationGrant
from app.db.session import get_db
from app.schemas.account_registration import (
    InvitationAcceptRequest,
    InvitationCreateRequest,
    InvitationResponse,
    RegistrationOtpRequest,
    RegistrationOtpVerifyRequest,
    RegistrationRequest,
    RegistrationResponse,
)
from app.services.account_registration import (
    DuplicateAccount,
    InvitationInvalid,
    InvitationNotFound,
    InvitationUnauthorized,
    OtpAttemptLimit,
    OtpExpired,
    OtpInvalid,
    OtpResendCooldown,
    RegistrationError,
    accept_invitation,
    create_invitation,
    resend_invitation,
    request_registration_otp,
    revoke_invitation,
    register_personal_account,
    request_invitation_otp,
    verify_registration_otp,
    verify_invitation_otp,
)
from app.services.email import EmailDeliveryError, create_email_sender
from app.services.authentication import normalize_email


router = APIRouter(prefix="/registration", tags=["registration"])
invitations_router = APIRouter(prefix="/invitations", tags=["invitations"])


def _sender(settings: Settings):
    return create_email_sender(settings)


def _trusted_source_ip(http_request: Request, settings: Settings) -> str | None:
    peer = http_request.client.host if http_request.client else None
    trusted = {
        value.strip()
        for value in settings.trusted_proxy_ips.split(",")
        if value.strip()
    }
    if peer not in trusted:
        return peer
    forwarded = http_request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return peer


@router.post("/otp/request", status_code=status.HTTP_202_ACCEPTED)
def registration_otp_request(
    request: RegistrationOtpRequest,
    http_request: Request,
    settings: Settings = Depends(get_settings),
) -> dict[str, str]:
    try:
        sender = _sender(settings)
        request_registration_otp(
            lambda: database_session.SessionLocal(),
            settings=settings,
            sender=sender,
            email=str(request.email),
            source_ip=_trusted_source_ip(http_request, settings),
        )
    except (EmailDeliveryError, OtpResendCooldown) as exc:
        if isinstance(exc, OtpResendCooldown):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Please wait before requesting another code",
            ) from exc
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Email service is unavailable",
        ) from exc
    return {
        "status": "If the email is eligible, a verification code has been sent",
    }


@router.post("/otp/verify")
def registration_otp_verify(
    request: RegistrationOtpVerifyRequest,
    http_request: Request,
    settings: Settings = Depends(get_settings),
) -> dict[str, str]:
    try:
        verify_registration_otp(
            lambda: database_session.SessionLocal(),
            settings=settings,
            email=str(request.email),
            otp=request.otp,
            source_ip=_trusted_source_ip(http_request, settings),
        )
    except OtpExpired as exc:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="Verification code has expired",
        ) from exc
    except OtpAttemptLimit as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Verification attempt limit reached",
        ) from exc
    except OtpInvalid as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid verification code",
        ) from exc
    except OtpExpired as exc:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="Verification code has expired",
        ) from exc
    except OtpAttemptLimit as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Verification attempt limit reached",
        ) from exc
    return {"status": "VERIFIED"}


@router.post("/account", response_model=RegistrationResponse)
def registration_account(
    request: RegistrationRequest,
    settings: Settings = Depends(get_settings),
) -> RegistrationResponse:
    try:
        user_id = register_personal_account(
            lambda: database_session.SessionLocal(),
            settings=settings,
            email=str(request.email),
            otp=request.otp,
            password=request.password,
        )
    except DuplicateAccount as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Registration is not available",
        ) from exc
    except RegistrationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Registration could not be completed",
        ) from exc
    with database_session.SessionLocal() as session:
        user = session.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Account provisioning failed",
        )
    return RegistrationResponse(
        id=user.id,
        email=user.email,
        global_role="PERSONAL",
    )


def _invitation_response(invitation: UserInvitation) -> InvitationResponse:
    return InvitationResponse(
        id=invitation.id,
        email_normalized=invitation.email_normalized,
        invitation_type=invitation.invitation_type,
        global_role=invitation.global_role,
        workspace_role=invitation.workspace_role,
        team_workspace_id=invitation.team_workspace_id,
        status=invitation.status,
        expires_at=invitation.expires_at,
        resend_count=invitation.resend_count,
        last_sent_at=invitation.last_sent_at,
        accepted_at=invitation.accepted_at,
        revoked_at=invitation.revoked_at,
        inviter_organization_position=invitation.inviter_organization_position,
        target_organization_position=invitation.target_organization_position,
        supervisor_user_id=invitation.supervisor_user_id,
    )


@invitations_router.post("/otp/request", status_code=status.HTTP_202_ACCEPTED)
def invitation_otp_request(
    request: RegistrationOtpRequest,
    http_request: Request,
    settings: Settings = Depends(get_settings),
) -> dict[str, str]:
    try:
        request_invitation_otp(
            lambda: database_session.SessionLocal(),
            settings=settings,
            sender=_sender(settings),
            email=str(request.email),
            source_ip=_trusted_source_ip(http_request, settings),
        )
    except (OtpResendCooldown, OtpAttemptLimit):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Permintaan OTP terlalu sering",
        )
    except EmailDeliveryError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Layanan email tidak tersedia",
        )
    return {
        "status": "Jika undangan tersedia, kode verifikasi telah dikirim"
    }


@invitations_router.post("/otp/verify")
def invitation_otp_verify(
    request: RegistrationOtpVerifyRequest,
    http_request: Request,
    settings: Settings = Depends(get_settings),
) -> dict[str, str]:
    try:
        grant_id = verify_invitation_otp(
            lambda: database_session.SessionLocal(),
            settings=settings,
            email=str(request.email),
            otp=request.otp,
            source_ip=_trusted_source_ip(http_request, settings),
        )
    except OtpExpired:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="Kode verifikasi telah kedaluwarsa",
        )
    except OtpAttemptLimit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Batas percobaan verifikasi tercapai",
        )
    except OtpInvalid:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Kode verifikasi tidak valid",
        )
    return {"status": "VERIFIED", "grant_id": str(grant_id)}


@invitations_router.post("", response_model=InvitationResponse)
def create_personnel_invitation(
    request: InvitationCreateRequest,
    invitation_type: str,
    current_user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> InvitationResponse:
    if invitation_type not in {"MANAGER", "SPV", "STAFF"}:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invitation type is not valid",
        )
    try:
        sender = _sender(settings)
        invitation_id = create_invitation(
            lambda: database_session.SessionLocal(),
            settings=settings,
            sender=sender,
            invited_by_user_id=current_user.id,
            email=str(request.email),
            invitation_type=invitation_type,
            team_workspace_ids=request.team_workspace_ids,
        )
    except EmailDeliveryError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Email service is unavailable",
        ) from exc
    except InvitationUnauthorized as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc
    except InvitationInvalid as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    with database_session.SessionLocal() as session:
        invitation = session.get(UserInvitation, invitation_id)
    if invitation is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Invitation provisioning failed",
        )
    return _invitation_response(invitation)


@invitations_router.get("/available", response_model=list[InvitationResponse])
def list_available_invitations(
    email: str,
    grant_id: UUID,
    db: Session = Depends(get_db),
) -> list[InvitationResponse]:
    now = datetime.now(timezone.utc)
    normalized = normalize_email(email)
    grant = db.get(OtpVerificationGrant, grant_id)
    if (
        grant is None
        or grant.used_at is not None
        or grant.expires_at <= now
        or grant.email_normalized != normalized
        or grant.purpose != "INVITATION_ACCEPTANCE"
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Grant verifikasi undangan tidak valid",
        )
    invitations = db.scalars(
        select(UserInvitation)
        .where(
            UserInvitation.email_normalized == normalized,
            UserInvitation.status == "PENDING",
            UserInvitation.expires_at > now,
        )
        .order_by(UserInvitation.created_at.desc())
    ).all()
    return [_invitation_response(invitation) for invitation in invitations]


@invitations_router.get("/mine", response_model=list[InvitationResponse])
def list_my_invitations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[InvitationResponse]:
    invitations = db.scalars(
        select(UserInvitation)
        .where(
            UserInvitation.email_normalized == current_user.email,
            UserInvitation.status == "PENDING",
        )
        .order_by(UserInvitation.created_at.desc())
    ).all()
    return [_invitation_response(invitation) for invitation in invitations]


@invitations_router.get("", response_model=list[InvitationResponse])
def list_invitations(
    invitation_type: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[InvitationResponse]:
    query = select(UserInvitation)
    if current_user.global_role == "SUPER_ADMIN":
        pass
    else:
        organization_workspace_ids = [
            row.workspace_id
            for row in db.scalars(
                select(WorkspaceMember).where(
                    WorkspaceMember.user_id == current_user.id,
                    WorkspaceMember.status == "ACTIVE",
                    WorkspaceMember.organization_position.in_(["OWNER", "MANAGER", "SPV"]),
                )
            ).all()
        ]
        scoped_ids = [
            row.team_workspace_id
            for row in db.scalars(
                select(WorkspaceAdminScope).where(
                    WorkspaceAdminScope.admin_user_id == current_user.id,
                    WorkspaceAdminScope.status == "ACTIVE",
                    WorkspaceAdminScope.revoked_at.is_(None),
                )
            ).all()
        ] if current_user.global_role == "ADMIN" else []
        workspace_ids = list(dict.fromkeys(organization_workspace_ids + scoped_ids))
        if not workspace_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invitation management is not authorized",
            )
        query = query.where(
            UserInvitation.team_workspace_id.in_(workspace_ids)
        )
    if invitation_type is not None:
        query = query.where(
            UserInvitation.invitation_type == invitation_type
        )
    invitations = db.scalars(
        query.order_by(
            UserInvitation.created_at.desc(),
            UserInvitation.id,
        )
    ).all()
    return [_invitation_response(invitation) for invitation in invitations]


@invitations_router.post("/{invitation_id}/resend")
def resend_personnel_invitation(
    invitation_id: UUID,
    current_user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> dict[str, str]:
    try:
        sender = _sender(settings)
        resend_invitation(
            lambda: database_session.SessionLocal(),
            settings=settings,
            sender=sender,
            requested_by_user_id=current_user.id,
            invitation_id=invitation_id,
        )
    except OtpResendCooldown as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(exc),
        ) from exc
    except EmailDeliveryError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Email service is unavailable",
        ) from exc
    except (InvitationUnauthorized, InvitationInvalid) as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc
    except InvitationNotFound as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    return {"status": "PENDING"}


@invitations_router.post("/{invitation_id}/revoke")
def revoke_personnel_invitation(
    invitation_id: UUID,
    current_user: User = Depends(get_current_user),
) -> dict[str, str]:
    try:
        revoke_invitation(
            lambda: database_session.SessionLocal(),
            revoked_by_user_id=current_user.id,
            invitation_id=invitation_id,
        )
    except InvitationUnauthorized as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc
    except (InvitationInvalid, InvitationNotFound) as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    return {"status": "REVOKED"}


@invitations_router.post("/{invitation_id}/accept")
def accept_personnel_invitation(
    invitation_id: UUID,
    request: InvitationAcceptRequest,
    settings: Settings = Depends(get_settings),
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None),
) -> dict[str, str]:
    accepted_by_user_id = None
    if authorization:
        parts = authorization.strip().split()
        if len(parts) == 2 and parts[0].lower() == "bearer":
            try:
                payload = verify_access_token(settings, parts[1])
                accepted_by_user_id = UUID(str(payload["sub"]))
            except (InvalidAccessToken, RuntimeError, KeyError, ValueError):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid or expired access token",
                )
            account = db.get(User, accepted_by_user_id)
            if (
                account is None
                or account.deleted_at is not None
                or account.account_status != "ACTIVE"
            ):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid or expired access token",
                )
    try:
        accepted_user_id = accept_invitation(
            lambda: database_session.SessionLocal(),
            invitation_id=invitation_id,
            email=str(request.email),
            password=request.password,
            accepted_by_user_id=accepted_by_user_id,
            grant_id=request.grant_id,
        )
    except OtpInvalid as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid verification code",
        ) from exc
    except EmailDeliveryError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Email service is unavailable",
        ) from exc
    except InvitationUnauthorized as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc
    except (InvitationInvalid, InvitationNotFound) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    return {"status": "ACCEPTED", "user_id": str(accepted_user_id)}
