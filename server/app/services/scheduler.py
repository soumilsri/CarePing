from __future__ import annotations

from datetime import UTC, datetime

from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.services.logic_engine import logic_engine


class SchedulerService:
    def __init__(self) -> None:
        self._scheduler = BackgroundScheduler(timezone="UTC")
        self._started = False

    def start(self) -> None:
        if self._started:
            return
        self._scheduler.add_job(self._run_daily_checkins, "cron", minute="*")
        self._scheduler.add_job(self._run_reminders, "cron", minute="*/5")
        self._scheduler.add_job(self._run_no_response_alerts, "cron", minute="*/5")
        self._scheduler.start()
        self._started = True

    def shutdown(self) -> None:
        if self._started:
            self._scheduler.shutdown(wait=False)
            self._started = False

    def _run_daily_checkins(self) -> None:
        with SessionLocal() as db:
            logic_engine.process_due_daily_checkins(db)

    def _run_reminders(self) -> None:
        with SessionLocal() as db:
            logic_engine.process_due_reminders(db)

    def _run_no_response_alerts(self) -> None:
        with SessionLocal() as db:
            logic_engine.process_no_response_alerts(db)

    def run_daily_checkins_now(self, db: Session) -> int:
        return logic_engine.process_due_daily_checkins(db, now_utc=datetime.now(UTC))

    def run_reminders_now(self, db: Session) -> int:
        return logic_engine.process_due_reminders(db)

    def run_no_response_now(self, db: Session) -> int:
        return logic_engine.process_no_response_alerts(db)


scheduler_service = SchedulerService()
