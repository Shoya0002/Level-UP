"""Catch-up: end every day that passed while the player was away. New on the server (the browser used to do this
only while a tab was open). See backend-logic.md section 7."""

from datetime import tzinfo

from app.game.day import end_day
from app.game.special import expire_specials

# A safety net against a corrupt clock: never loop more than about ten years of days.
MAX_DAYS = 3660


def catch_up(g: dict, now: int, tz: tzinfo) -> dict:
    """End each day whose end has passed, oldest first, each with its full penalty. Special quests that ran out
    before a day end are penalised first, at their own deadline, then moved to history by that day end. Finally
    quests that ran out since the last day end are penalised. Returns {"state", "events", "daysEnded"}."""
    events: list[dict] = []
    days_ended = 0
    while g.get("onboarded") and g["dayEndsAt"] <= now and days_ended < MAX_DAYS:
        r = expire_specials(g, g["dayEndsAt"])
        events.extend(r["events"])
        r = end_day(r["state"], tz)
        events.extend(r["events"])
        g = r["state"]
        days_ended += 1
    if g.get("onboarded"):
        r = expire_specials(g, now)
        events.extend(r["events"])
        g = r["state"]
    return {"state": g, "events": events, "daysEnded": days_ended}
