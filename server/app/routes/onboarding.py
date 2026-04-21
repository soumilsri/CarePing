from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas import OnboardingCreate, OnboardingResponse
from app.services.logic_engine import logic_engine


router = APIRouter(tags=["onboarding"])


@router.post("/onboarding", response_model=OnboardingResponse)
def create_onboarding(payload: OnboardingCreate, db: Session = Depends(get_db)) -> OnboardingResponse:
    user = logic_engine.create_or_update_user(
        db,
        parent_name=payload.parent_name,
        parent_phone=payload.parent_phone,
        child_phone=payload.child_phone,
        morning_time=payload.morning_time,
    )
    logic_engine.send_activation_message(db, user)
    return OnboardingResponse(
        user_id=user.id,
        is_active=user.is_active,
        message="Onboarding saved. Activation message sent to parent on WhatsApp.",
    )
