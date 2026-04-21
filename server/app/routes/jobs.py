from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.scheduler import scheduler_service


router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("/run-daily-checkins")
def run_daily_checkins(db: Session = Depends(get_db)) -> dict:
    sent = scheduler_service.run_daily_checkins_now(db)
    return {"status": "ok", "daily_checkins_sent": sent}


@router.post("/run-reminders")
def run_reminders(db: Session = Depends(get_db)) -> dict:
    sent = scheduler_service.run_reminders_now(db)
    return {"status": "ok", "reminders_sent": sent}


@router.post("/run-no-response-alerts")
def run_no_response_alerts(db: Session = Depends(get_db)) -> dict:
    alerts = scheduler_service.run_no_response_now(db)
    return {"status": "ok", "alerts_sent": alerts}
