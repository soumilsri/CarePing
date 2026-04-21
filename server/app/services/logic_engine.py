from __future__ import annotations

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.config import settings
from app.db.models import Checkin, User
from app.services.utils import normalize_phone
from app.services.whatsapp_service import whatsapp_service


class LogicEngine:
    def create_or_update_user(
        self,
        db: Session,
        *,
        parent_name: str,
        parent_phone: str,
        child_phone: str,
        morning_time: str,
    ) -> User:
        parent_phone_n = normalize_phone(parent_phone)
        child_phone_n = normalize_phone(child_phone)
        user = db.query(User).filter(User.parent_phone == parent_phone_n).one_or_none()
        if user is None:
            user = User(
                parent_name=parent_name,
                parent_phone=parent_phone_n,
                child_phone=child_phone_n,
                morning_time=morning_time,
                is_active=False,
            )
            db.add(user)
        else:
            user.parent_name = parent_name
            user.child_phone = child_phone_n
            user.morning_time = morning_time
        db.commit()
        db.refresh(user)
        return user

    def send_activation_message(self, db: Session, user: User) -> None:
        message = (
            f"Namaste {user.parent_name} 🙏\n\n"
            "I am your daily care assistant from your son/daughter.\n"
            "I will check in daily and remind you about medicines.\n\n"
            "Reply YES to start 🙂"
        )
        whatsapp_service.send_text_message(
            phone=user.parent_phone,
            message=message,
        )

    def handle_parent_reply(self, db: Session, from_phone: str, body: str) -> dict:
        normalized_phone = normalize_phone(from_phone)
        text = body.strip().lower()
        user = db.query(User).filter(User.parent_phone == normalized_phone).one_or_none()
        if user is None:
            return {"status": "ignored", "reason": "unknown parent"}

        # Lean MVP: first parent reply activates check-ins.
        if not user.is_active:
            user.is_active = True
            db.commit()
            whatsapp_service.send_text_message(
                phone=user.parent_phone,
                message="Thank you 🙏 Daily check-ins are now active.",
            )
            if text not in {"1", "2"}:
                return {"status": "activated", "user_id": user.id}

        if text not in {"1", "2"}:
            return {"status": "ignored", "reason": "unsupported input"}

        pending = (
            db.query(Checkin)
            .filter(and_(Checkin.user_id == user.id, Checkin.status.in_(["pending", "not_yet"])))
            .order_by(Checkin.scheduled_at.desc())
            .first()
        )
        if pending is None:
            return {"status": "ignored", "reason": "no pending checkin"}

        if text == "1":
            pending.status = "yes"
            pending.responded_at = datetime.utcnow()
            db.commit()
            whatsapp_service.send_text_message(
                phone=user.parent_phone,
                message="Great 👍 Stay healthy!",
            )
            return {"status": "recorded_yes", "checkin_id": pending.id}

        pending.status = "not_yet"
        pending.responded_at = datetime.utcnow()
        db.commit()
        return {"status": "recorded_not_yet", "checkin_id": pending.id}

    def process_due_daily_checkins(self, db: Session, now_utc: datetime | None = None) -> int:
        now_utc = now_utc or datetime.now(UTC)
        schedule_tz = ZoneInfo(settings.default_timezone)
        sent_count = 0
        users = db.query(User).filter(User.is_active.is_(True)).all()
        for user in users:
            local_now = now_utc.astimezone(schedule_tz)
            if local_now.strftime("%H:%M") != user.morning_time:
                continue

            window_start = local_now.replace(second=0, microsecond=0) - timedelta(minutes=1)
            window_end = local_now.replace(second=0, microsecond=0) + timedelta(minutes=1)
            window_start_utc = window_start.astimezone(UTC).replace(tzinfo=None)
            window_end_utc = window_end.astimezone(UTC).replace(tzinfo=None)
            exists = (
                db.query(Checkin)
                .filter(
                    and_(
                        Checkin.user_id == user.id,
                        Checkin.scheduled_at >= window_start_utc,
                        Checkin.scheduled_at <= window_end_utc,
                    )
                )
                .first()
            )
            if exists:
                continue

            message = "Good morning Uncle/Aunty 😊\n\nDid you take your medicines?\n\n1. Yes ✅\n2. Not yet ⏳"
            checkin = Checkin(
                user_id=user.id,
                scheduled_at=now_utc.replace(tzinfo=None),
                status="pending",
            )
            db.add(checkin)
            db.commit()
            whatsapp_service.send_text_message(
                phone=user.parent_phone,
                message=message,
            )
            sent_count += 1
        return sent_count

    def process_due_reminders(self, db: Session) -> int:
        now = datetime.utcnow().replace(second=0, microsecond=0)
        threshold = now - timedelta(minutes=30)
        reminders = (
            db.query(Checkin, User)
            .join(User, User.id == Checkin.user_id)
            .filter(
                and_(
                    Checkin.status == "not_yet",
                    Checkin.responded_at.is_not(None),
                    Checkin.responded_at <= threshold,
                )
            )
            .all()
        )
        count = 0
        for checkin, user in reminders:
            whatsapp_service.send_text_message(
                phone=user.parent_phone,
                message="Just a reminder 😊 please take your medicines.",
            )
            # Move back to pending so reminder is sent once and no-response polling can escalate.
            checkin.status = "pending"
            db.commit()
            count += 1
        return count

    def process_no_response_alerts(self, db: Session) -> int:
        threshold = datetime.utcnow() - timedelta(hours=1)
        rows = (
            db.query(Checkin, User)
            .join(User, User.id == Checkin.user_id)
            .filter(
                and_(
                    Checkin.status == "pending",
                    Checkin.scheduled_at <= threshold,
                )
            )
            .all()
        )
        count = 0
        for checkin, user in rows:
            checkin.status = "no_response"
            db.commit()
            whatsapp_service.send_text_message(
                phone=user.child_phone,
                message=f"Alert ⚠️\n\nNo response from {user.parent_name} for morning check-in today. You may want to check.",
            )
            count += 1
        return count


logic_engine = LogicEngine()
