from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from app.config import settings
from app.db.database import get_db
from app.services.logic_engine import logic_engine


router = APIRouter(tags=["webhook"])


@router.get("/webhook")
def verify_webhook(
    mode: str = Query(alias="hub.mode"),
    token: str = Query(alias="hub.verify_token"),
    challenge: str = Query(alias="hub.challenge"),
):
    if mode == "subscribe" and token == settings.webhook_verify_token:
        return int(challenge)
    raise HTTPException(status_code=403, detail="Webhook verification failed")


@router.post("/webhook")
async def receive_webhook(request: Request, db: Session = Depends(get_db)) -> dict[str, Any]:
    payload = await request.json()
    messages = _extract_incoming_messages(payload)
    processed = 0
    ignored = 0

    for msg in messages:
        from_phone = msg.get("from")
        body = ((msg.get("text") or {}).get("body") or "").strip()
        if not from_phone:
            ignored += 1
            continue

        logic_engine.handle_parent_reply(db, from_phone, body)
        processed += 1

    return {"status": "ok", "processed": processed, "ignored": ignored}


def _extract_incoming_messages(payload: dict[str, Any]) -> list[dict[str, Any]]:
    messages: list[dict[str, Any]] = []
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value") or {}
            messages.extend(value.get("messages", []))
    return messages
