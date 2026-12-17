from fastapi import APIRouter

from app.api.auth import router as auth_router
from app.api.health import router as health_router
from app.api.matters import router as matters_router
from app.api.follow_ups import router as follow_ups_router
from app.api.tasks import router as tasks_router
from app.api.workspaces import router as workspaces_router
from app.api.sync_conflicts import router as sync_conflicts_router
from app.api.account_registration import (
    invitations_router,
    router as account_registration_router,
)
from app.api.app_releases import router as app_releases_router


api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(workspaces_router)
api_router.include_router(matters_router)
api_router.include_router(tasks_router)
api_router.include_router(follow_ups_router)
api_router.include_router(sync_conflicts_router)
api_router.include_router(account_registration_router)
api_router.include_router(invitations_router)
api_router.include_router(app_releases_router)
