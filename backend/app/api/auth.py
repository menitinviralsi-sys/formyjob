from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.core.config import Settings, get_settings
from app.db.models.identity import User
from app.db import session as database_session
from app.schemas.auth import (
    CurrentUserResponse,
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
    TokenResponse,
)
from app.services.authentication import (
    InvalidCredentials,
    RefreshTokenInvalid,
    login,
    logout,
    refresh,
)


router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/login", response_model=TokenResponse)
def login_endpoint(
    request: LoginRequest,
    settings: Settings = Depends(get_settings),
) -> TokenResponse:
    try:
        access_token, refresh_token, expires_in = login(
            lambda: database_session.SessionLocal(),
            settings,
            email=request.email,
            password=request.password,
        )
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication is unavailable",
        ) from exc
    except InvalidCredentials as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        ) from exc
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=expires_in,
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_endpoint(
    request: RefreshRequest,
    settings: Settings = Depends(get_settings),
) -> TokenResponse:
    try:
        access_token, refresh_token, expires_in = refresh(
            lambda: database_session.SessionLocal(),
            settings,
            refresh_token=request.refresh_token,
        )
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication is unavailable",
        ) from exc
    except RefreshTokenInvalid as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh session",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=expires_in,
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout_endpoint(
    request: LogoutRequest,
    current_user: User = Depends(get_current_user),
) -> None:
    logout(
        lambda: database_session.SessionLocal(),
        current_user_id=current_user.id,
        refresh_token=request.refresh_token,
    )
    return None


@router.get("/me", response_model=CurrentUserResponse)
def me_endpoint(current_user: User = Depends(get_current_user)) -> CurrentUserResponse:
    return CurrentUserResponse(
        id=current_user.id,
        email=current_user.email,
        global_role=current_user.global_role,
        account_status=current_user.account_status,
        last_login_at=current_user.last_login_at,
    )
