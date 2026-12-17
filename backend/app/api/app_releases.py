from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.db.session import get_db
from app.schemas.app_releases import AndroidReleaseResponse
from app.services.android_releases import (
    AndroidReleaseNotFoundError,
    AndroidReleaseUnavailableError,
    get_latest_android_release,
)

router = APIRouter(prefix="/app-releases", tags=["app-releases"])


@router.get("/android/latest", response_model=AndroidReleaseResponse)
def latest_android_release(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> AndroidReleaseResponse:
    try:
        return get_latest_android_release(
            db=db,
            storage_base_url=settings.android_release_storage_base_url,
        )
    except AndroidReleaseNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Android release not found",
        ) from exc
    except AndroidReleaseUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Android release metadata is unavailable",
        ) from exc
    except SQLAlchemyError as exc:
        try:
            db.rollback()
        except Exception:
            pass
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Android release metadata is unavailable",
        ) from exc
