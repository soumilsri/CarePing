from datetime import datetime

from fastapi import APIRouter

from app.config import settings
from app.schemas import HealthResponse


router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    return HealthResponse(status="healthy", environment=settings.env, timestamp=datetime.utcnow())
