"""The scheduler's tick (POST /internal/tick, every 5 minutes): ends due days for every player, expires overdue
special quests, checks titles (all through the normal Runner) and sends the pushes that are due."""

import logging
import uuid

from sqlalchemy import delete, exists, or_, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.game.day import risk_state
from app.game.quests import pending_dailies
from app.game.rules import AMBER_WINDOW_MS
from app.models import Player, PushLog, PushSubscription, SpecialQuest
from app.push import Pusher
from app.service import Clock, Rand, Runner, from_ms, load_state

log = logging.getLogger("levelup.tick")


def _due_players(db: Session, now: int) -> list[uuid.UUID]:
    t = from_ms(now)
    overdue = exists().where(
        SpecialQuest.player_id == Player.id, SpecialQuest.status == "active", SpecialQuest.deadline_at <= t
    )
    return list(db.scalars(select(Player.id).where(Player.onboarded.is_(True), or_(Player.day_ends_at <= t, overdue))))


def _messages(g: dict, player: Player, now: int) -> list[tuple[str, dict]]:
    """The pushes this player is due right now: (kind, payload). Only inside the last two hours of the day."""
    left = g["dayEndsAt"] - now
    if left <= 0 or left > AMBER_WINDOW_MS:
        return []
    out: list[tuple[str, dict]] = []
    open_n = len(pending_dailies(g))
    hours = max(1, round(left / 3_600_000))
    if player.quest_reminders and open_n:
        s = "" if open_n == 1 else "s"
        out.append(
            (
                "reminder",
                {"title": "Daily quests waiting", "body": f"{open_n} quest{s} still open. About {hours}h left today."},
            )
        )
    if player.warnings:
        risk = risk_state(g, now)
        if risk["tone"] == "red":
            out.append(
                (
                    "red",
                    {
                        "title": "WARNING: level at risk",
                        "body": f"Failing today drops you to level {risk['lowerLevel']}. {risk['riskXp']} XP at stake.",
                    },
                )
            )
        elif risk["tone"] == "amber":
            out.append(
                ("amber", {"title": "XP at stake", "body": f"{risk['riskXp']} XP is on the line with under 2h left."})
            )
    return [(k, {**p, "url": "/home", "tag": f"levelup-{k}"}) for k, p in out]


def run_tick(db: Session, clock: Clock, rand: Rand, pusher: Pusher) -> dict:
    now = clock()
    ended = failed = 0
    for pid in _due_players(db, now):
        try:
            res = Runner(pid, db, lambda: now, rand, None).run(lambda g, _c: {"state": g})
            ended += 1 if res else 0
        except Exception:
            db.rollback()
            failed += 1
            log.exception("tick: could not catch up player %s", pid)

    sent = 0
    ids = list(db.scalars(select(PushSubscription.player_id).distinct()))
    for pid in ids:
        try:
            player = db.get(Player, pid)
            if not player or not player.onboarded:
                continue
            g = load_state(db, player, now)
            subs = list(db.scalars(select(PushSubscription).where(PushSubscription.player_id == pid)))
            for kind, payload in _messages(g, player, now):
                key = from_ms(g["dayEndsAt"]).isoformat()
                row = db.execute(
                    pg_insert(PushLog)
                    .values(player_id=pid, kind=kind, day_key=key)
                    .on_conflict_do_nothing()
                    .returning(PushLog.kind)
                ).first()
                if row is None:  # already sent for this day
                    continue
                delivered = False
                for s in subs:
                    r = pusher.send(s.endpoint, s.p256dh, s.auth, payload)
                    if r == "gone":
                        db.execute(delete(PushSubscription).where(PushSubscription.id == s.id))
                    delivered = delivered or r == "ok"
                if delivered:
                    sent += 1
                else:  # nothing got through: forget it so the next tick tries again
                    db.execute(
                        delete(PushLog).where(PushLog.player_id == pid, PushLog.kind == kind, PushLog.day_key == key)
                    )
            db.commit()
        except Exception:
            db.rollback()
            failed += 1
            log.exception("tick: push failed for player %s", pid)
    return {"daysChecked": ended, "pushesSent": sent, "failed": failed}
