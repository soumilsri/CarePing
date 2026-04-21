from __future__ import annotations

from time import sleep
from typing import Any

import httpx

from app.config import settings


class WhatsAppService:
    def __init__(self) -> None:
        self.base_url = (
            f"https://graph.facebook.com/{settings.whatsapp_api_version}/"
            f"{settings.whatsapp_phone_number_id}/messages"
        )

    def send_text_message(
        self,
        *,
        phone: str,
        message: str,
    ) -> dict[str, Any]:
        payload = {
            "messaging_product": "whatsapp",
            "to": phone,
            "type": "text",
            "text": {"preview_url": False, "body": message},
        }

        headers = {
            "Authorization": f"Bearer {settings.whatsapp_access_token}",
            "Content-Type": "application/json",
        }

        if not settings.whatsapp_access_token or not settings.whatsapp_phone_number_id:
            return {"status": "skipped", "reason": "WhatsApp credentials not configured"}

        last_error: str | None = None
        for wait_seconds in (0, 1, 2):
            if wait_seconds:
                sleep(wait_seconds)
            try:
                response = httpx.post(self.base_url, headers=headers, json=payload, timeout=20.0)
                response.raise_for_status()
                return {"status": "sent", "response": response.json()}
            except Exception as exc:  # pragma: no cover - network failures are environment-specific
                last_error = str(exc)

        return {"status": "failed", "error": last_error or "unknown error"}


whatsapp_service = WhatsAppService()
