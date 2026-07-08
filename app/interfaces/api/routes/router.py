from fastapi import APIRouter

from app.interfaces.api.routes.base import root_router
from app.interfaces.api.routes.brief import router as brief_router

router = APIRouter(
    prefix="/v1",
)

router.include_router(brief_router)
router.include_router(root_router)
