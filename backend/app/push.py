"""Web Push sending. A thin wrapper so tests can swap in a fake (`get_pusher` is a dependency)."""

import json

from fastapi import Depends
from pywebpush import WebPushException, webpush

from app.config import Settings, get_settings


class Pusher:
    def __init__(self, settings: Settings):
        self.private_key = settings.vapid_private_key
        self.subject = settings.vapid_subject

    @property
    def configured(self) -> bool:
        return bool(self.private_key)

    def send(self, endpoint: str, p256dh: str, auth: str, payload: dict) -> str:
        """ "ok", "gone" (the subscription is dead and should be removed) or "error" (try again at the next tick)."""
        if not self.configured:
            return "error"
        try:
            webpush(
                subscription_info={"endpoint": endpoint, "keys": {"p256dh": p256dh, "auth": auth}},
                data=json.dumps(payload),
                vapid_private_key=self.private_key,
                vapid_claims={"sub": self.subject},
                ttl=3600,
            )
        except WebPushException as e:
            status = getattr(e.response, "status_code", None)
            return "gone" if status in (404, 410) else "error"
        except Exception:  # noqa: BLE001  network trouble, a malformed key... never break the tick
            return "error"
        return "ok"


def get_pusher(settings: Settings = Depends(get_settings)) -> Pusher:
    return Pusher(settings)
