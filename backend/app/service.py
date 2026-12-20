"""Between the database and the game rules.

Every action goes through `Runner.run`: lock the player row, load the state, end any days that passed (catch-up),
run the rule, save what changed, reload and answer `{state, events}`. The rules themselves (app/game) never see
the database; they work on a plain dict with the same shape as GameState in src/lib/game/types.ts.
"""

import base64
import random
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime, tzinfo
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import httpx2 as httpx
from fastapi import Depends, Header, HTTPException
from sqlalchemy import delete, exists, insert, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.auth import current_user_id
from app.config import Settings, get_settings
from app.db import get_db
from app.game.catch_up import catch_up
from app.game.history import log_ranks
from app.game.quests import standing_events
from app.game.rules import DAY_MS
from app.game.titles import award_titles, describe
from app.models import (
    DailyQuest,
    DayRecord,
    DayRecordQuest,
    Domain,
    InventoryItem,
    PendingDomainChange,
    PendingReport,
    Player,
    Potion,
    RankChange,
    SpecialQuest,
    TitleEarned,
    XpEntry,
)

# ---------------------------------------------------------------------------------------------------------------
# Small helpers


def new_uuid() -> str:
    return str(uuid.uuid4())


def to_ms(dt: datetime) -> int:
    return round(dt.timestamp() * 1000)


def from_ms(ms: int) -> datetime:
    return datetime.fromtimestamp(ms / 1000, UTC)


def parse_id(raw: str) -> str:
    """A path id as the canonical uuid string, or 404 (ids that are not uuids can not exist)."""
    try:
        return str(uuid.UUID(raw))
    except ValueError:
        raise HTTPException(404, "Not found") from None


def _opt(ms: int | None) -> datetime | None:
    return from_ms(ms) if ms else None


# ---------------------------------------------------------------------------------------------------------------
# Rows -> state


def load_state(db: Session, player: Player, now: int) -> dict:
    """The player's full GameState, built from the rows."""
    pid = player.id
    domains = db.scalars(
        select(Domain).where(Domain.player_id == pid).order_by(Domain.position, Domain.created_at, Domain.id)
    ).all()
    dailies = db.scalars(
        select(DailyQuest).where(DailyQuest.player_id == pid).order_by(DailyQuest.created_at, DailyQuest.id)
    ).all()
    specials = db.scalars(
        select(SpecialQuest).where(SpecialQuest.player_id == pid).order_by(SpecialQuest.created_at, SpecialQuest.id)
    ).all()
    potions = db.scalars(select(Potion).where(Potion.player_id == pid).order_by(Potion.created_at, Potion.id)).all()
    inventory = db.scalars(select(InventoryItem).where(InventoryItem.player_id == pid)).all()
    records = db.scalars(select(DayRecord).where(DayRecord.player_id == pid).order_by(DayRecord.id)).all()
    record_quests: dict[int, list[DayRecordQuest]] = {}
    if records:
        rows = db.scalars(
            select(DayRecordQuest)
            .where(DayRecordQuest.day_record_id.in_([r.id for r in records]))
            .order_by(DayRecordQuest.id)
        ).all()
        for q in rows:
            record_quests.setdefault(q.day_record_id, []).append(q)
    xp_log = db.scalars(select(XpEntry).where(XpEntry.player_id == pid).order_by(XpEntry.id)).all()
    ranks = db.scalars(select(RankChange).where(RankChange.player_id == pid).order_by(RankChange.id)).all()
    reports = db.scalars(
        select(PendingReport).where(PendingReport.player_id == pid).order_by(PendingReport.ended_at, PendingReport.id)
    ).all()
    changes = db.scalars(
        select(PendingDomainChange)
        .where(PendingDomainChange.player_id == pid)
        .order_by(PendingDomainChange.created_at, PendingDomainChange.id)
    ).all()

    earned = db.scalars(
        select(TitleEarned).where(TitleEarned.player_id == pid).order_by(TitleEarned.earned_at, TitleEarned.id)
    ).all()
    dom_names = {str(d.id): d.name for d in domains}
    titles = []
    for t in earned:
        name, line = describe(t.title_key, dom_names.get(str(t.domain_id)))
        titles.append(
            {
                "key": t.title_key,
                "name": name,
                "line": line,
                "earnedAt": to_ms(t.earned_at),
                **({"domainId": str(t.domain_id)} if t.domain_id else {}),
            }
        )

    avatar_url = None
    if player.avatar_id == "up" and player.avatar_image:
        avatar_url = "data:image/webp;base64," + base64.b64encode(player.avatar_image).decode()
    p = {
        "nickname": player.nickname,
        "realName": player.real_name,
        "dateOfBirth": player.date_of_birth.isoformat() if player.date_of_birth else "",
        "gender": player.gender,
        "weightKg": float(player.weight_kg) if player.weight_kg is not None else None,
        "heightCm": float(player.height_cm) if player.height_cm is not None else None,
        "avatarId": player.avatar_id,
    }
    if avatar_url:
        p["avatarUrl"] = avatar_url
    settings = {"questReminders": player.quest_reminders, "warnings": player.warnings, "dayEnd": player.day_end}
    if player.next_day_end:
        settings["nextDayEnd"] = player.next_day_end
    if player.last_backup_at:
        settings["lastBackupAt"] = to_ms(player.last_backup_at)

    def special(q: SpecialQuest) -> dict:
        out = {
            "id": str(q.id),
            "name": q.name,
            "domainId": str(q.domain_id),
            "rank": q.rank,
            "status": q.status,
            "durationDays": q.duration_days,
            "deadlineAt": to_ms(q.deadline_at) if q.deadline_at else 0,
        }
        if q.note:
            out["note"] = q.note
        if q.accepted_at:
            out["acceptedAt"] = to_ms(q.accepted_at)
        if q.ended_at:
            out["endedAt"] = to_ms(q.ended_at)
        if q.reward is not None:
            out["reward"] = q.reward
        return out

    def potion(x: Potion) -> dict:
        return {
            "id": str(x.id),
            "name": x.name,
            "rank": x.rank,
            "category": x.category,
            "effect": x.effect,
            "rule": x.rule,
            "price": x.price,
        }

    def change(c: PendingDomainChange) -> dict:
        out = {"domainId": str(c.domain_id), "kind": c.kind}
        if c.kind == "weight":
            out["weight"] = c.weight
        return out

    return {
        "onboarded": player.onboarded,
        "player": p,
        "settings": settings,
        "drachmae": player.drachmae,
        "domains": [
            {"id": str(d.id), "name": d.name, "weight": d.weight, "level": d.level, "xp": d.xp} for d in domains
        ],
        "dailyQuests": [
            {
                "id": str(q.id),
                "name": q.name,
                "domainId": str(q.domain_id),
                "rank": q.rank,
                "done": q.done,
                "startsTomorrow": q.starts_tomorrow,
            }
            for q in dailies
        ],
        "specialQuests": [special(q) for q in specials],
        "potions": [potion(x) for x in potions if not x.retired],
        "retired": [potion(x) for x in potions if x.retired],
        "inventory": {str(i.potion_id): i.qty for i in inventory},
        "days": [
            {
                "date": r.date.isoformat(),
                "quests": [
                    {"name": q.name, "rank": q.rank, "domainId": str(q.domain_id), "done": q.done, "xp": q.xp}
                    for q in record_quests.get(r.id, [])
                ],
            }
            for r in records
        ],
        "xpLog": [
            {
                "at": to_ms(e.at),
                "domainId": str(e.domain_id),
                "source": e.source,
                "name": e.name,
                "amount": e.amount,
                "levelAfter": e.level_after,
            }
            for e in xp_log
        ],
        "rankHistory": [{"kind": r.kind, "from": r.from_rank, "to": r.to_rank, "at": to_ms(r.at)} for r in ranks],
        "now": now,
        "dayEndsAt": to_ms(player.day_ends_at) if player.day_ends_at else now + DAY_MS,
        "dayStart": player.day_start or {"level": 1, "xp": 0, "need": 39},
        "pendingReports": [r.report for r in reports],
        "pendingDomainChanges": [change(c) for c in changes],
        "titles": titles,
        "equippedTitle": player.equipped_title if any(t["key"] == player.equipped_title for t in titles) else None,
        "guideSeen": player.guide_seen,
    }


# ---------------------------------------------------------------------------------------------------------------
# State -> rows


def _by_key(items: list[dict], key: str = "id") -> dict:
    return {x[key]: x for x in items}


def _appended(before: list, after: list, keep: Callable[[dict], bool], what: str) -> list:
    """History lists only ever grow at the end (apart from entries wiped with a deleted domain). Returns the
    entries that are new."""
    surviving = [x for x in before if keep(x)]
    if len(after) < len(surviving):
        raise RuntimeError(f"{what}: the list shrank")
    return after[len(surviving) :]


def persist(db: Session, player: Player, before: dict, after: dict) -> None:
    """Write the difference between the state as it was loaded (`before`) and the state after the action."""
    pid = player.id

    # --- the player row
    p, s = after["player"], after["settings"]
    player.onboarded = after["onboarded"]
    player.nickname = p["nickname"]
    player.real_name = p["realName"]
    player.date_of_birth = date.fromisoformat(p["dateOfBirth"]) if p["dateOfBirth"] else None
    player.gender = p["gender"]
    player.weight_kg = p["weightKg"]
    player.height_cm = p["heightCm"]
    player.avatar_id = p["avatarId"]
    if p["avatarId"] != "up":
        player.avatar_image = None
    player.drachmae = after["drachmae"]
    player.day_end = s["dayEnd"]
    player.next_day_end = s.get("nextDayEnd")
    player.quest_reminders = s["questReminders"]
    player.warnings = s["warnings"]
    player.last_backup_at = _opt(s.get("lastBackupAt"))
    player.day_ends_at = from_ms(after["dayEndsAt"])
    player.day_start = after["dayStart"]
    player.equipped_title = after.get("equippedTitle")
    player.guide_seen = after.get("guideSeen", player.guide_seen)
    db.flush()

    # --- domains (position follows the list order)
    b = _by_key(before["domains"])
    b_pos = {d["id"]: i for i, d in enumerate(before["domains"])}
    for i, d in enumerate(after["domains"]):
        row = {"name": d["name"], "weight": d["weight"], "level": d["level"], "xp": d["xp"], "position": i}
        if d["id"] not in b:
            db.execute(insert(Domain).values(id=uuid.UUID(d["id"]), player_id=pid, **row))
        elif b[d["id"]] != d or b_pos[d["id"]] != i:
            db.execute(update(Domain).where(Domain.id == uuid.UUID(d["id"])).values(**row))
    removed_domains = [uuid.UUID(i) for i in b if i not in _by_key(after["domains"])]

    # --- potions (listed + retired are one table)
    def potion_rows(g: dict) -> dict:
        return {**_by_key(g["potions"]), **_by_key(g["retired"])}

    bp, ap = potion_rows(before), potion_rows(after)
    retired_ids = {x["id"] for x in after["retired"]}
    for pidx, x in ap.items():
        row = {
            "name": x["name"],
            "rank": x["rank"],
            "category": x["category"],
            "effect": x["effect"],
            "rule": x["rule"],
            "price": x["price"],
            "retired": pidx in retired_ids,
        }
        if pidx not in bp:
            db.execute(insert(Potion).values(id=uuid.UUID(pidx), player_id=pid, **row))
        elif bp[pidx] != x or (pidx in {r["id"] for r in before["retired"]}) != row["retired"]:
            db.execute(update(Potion).where(Potion.id == uuid.UUID(pidx)).values(**row))
    removed_potions = [uuid.UUID(i) for i in bp if i not in ap]
    db.flush()

    # --- daily quests
    bd = _by_key(before["dailyQuests"])
    for q in after["dailyQuests"]:
        row = {
            "domain_id": uuid.UUID(q["domainId"]),
            "name": q["name"],
            "rank": q["rank"],
            "done": q["done"],
            "starts_tomorrow": bool(q.get("startsTomorrow")),
        }
        if q["id"] not in bd:
            db.execute(insert(DailyQuest).values(id=uuid.UUID(q["id"]), player_id=pid, **row))
        elif bd[q["id"]] != q:
            db.execute(update(DailyQuest).where(DailyQuest.id == uuid.UUID(q["id"])).values(**row))
    removed_dailies = [uuid.UUID(i) for i in bd if i not in _by_key(after["dailyQuests"])]

    # --- special quests
    bs = _by_key(before["specialQuests"])
    for q in after["specialQuests"]:
        row = {
            "domain_id": uuid.UUID(q["domainId"]),
            "name": q["name"],
            "rank": q["rank"],
            "note": q.get("note"),
            "status": q["status"],
            "duration_days": q["durationDays"],
            "deadline_at": _opt(q["deadlineAt"]),
            "accepted_at": _opt(q.get("acceptedAt")),
            "ended_at": _opt(q.get("endedAt")),
            "reward": q.get("reward"),
        }
        if q["id"] not in bs:
            db.execute(insert(SpecialQuest).values(id=uuid.UUID(q["id"]), player_id=pid, **row))
        elif bs[q["id"]] != q:
            db.execute(update(SpecialQuest).where(SpecialQuest.id == uuid.UUID(q["id"])).values(**row))
    removed_specials = [uuid.UUID(i) for i in bs if i not in _by_key(after["specialQuests"])]

    # --- inventory (only for potions that still exist)
    for potion_id, qty in after["inventory"].items():
        if potion_id not in ap or before["inventory"].get(potion_id) == qty:
            continue
        stmt = pg_insert(InventoryItem).values(player_id=pid, potion_id=uuid.UUID(potion_id), qty=qty)
        db.execute(stmt.on_conflict_do_update(index_elements=["player_id", "potion_id"], set_={"qty": qty}))

    # --- scheduled domain changes (one per domain)
    bc, ac = _by_key(before["pendingDomainChanges"], "domainId"), _by_key(after["pendingDomainChanges"], "domainId")
    for dom, c in ac.items():
        if bc.get(dom) == c:
            continue
        if dom in bc:
            db.execute(delete(PendingDomainChange).where(PendingDomainChange.domain_id == uuid.UUID(dom)))
        db.execute(
            insert(PendingDomainChange).values(
                player_id=pid, domain_id=uuid.UUID(dom), kind=c["kind"], weight=c.get("weight")
            )
        )
    for dom in bc:
        if dom not in ac and uuid.UUID(dom) not in removed_domains:
            db.execute(delete(PendingDomainChange).where(PendingDomainChange.domain_id == uuid.UUID(dom)))

    # --- append-only history
    remaining = {d["id"] for d in after["domains"]}
    for e in _appended(before["xpLog"], after["xpLog"], lambda x: x["domainId"] in remaining, "xpLog"):
        db.execute(
            insert(XpEntry).values(
                player_id=pid,
                domain_id=uuid.UUID(e["domainId"]),
                at=from_ms(e["at"]),
                source=e["source"],
                name=e["name"],
                amount=e["amount"],
                level_after=e["levelAfter"],
            )
        )
    for r in _appended(before["rankHistory"], after["rankHistory"], lambda _x: True, "rankHistory"):
        db.execute(
            insert(RankChange).values(
                player_id=pid, kind=r["kind"], from_rank=r["from"], to_rank=r["to"], at=from_ms(r["at"])
            )
        )
    keep_day = lambda r: any(q["domainId"] in remaining for q in r["quests"])
    for r in _appended(before["days"], after["days"], keep_day, "days"):
        rid = db.execute(
            insert(DayRecord).values(player_id=pid, date=date.fromisoformat(r["date"])).returning(DayRecord.id)
        ).scalar_one()
        db.execute(
            insert(DayRecordQuest),
            [
                {
                    "day_record_id": rid,
                    "domain_id": uuid.UUID(q["domainId"]),
                    "name": q["name"],
                    "rank": q["rank"],
                    "done": q["done"],
                    "xp": q["xp"],
                }
                for q in r["quests"]
            ],
        )

    # --- Daily Reports the player has not seen (keyed by the day's end)
    br, ar = _by_key(before["pendingReports"], "endedAt"), _by_key(after["pendingReports"], "endedAt")
    for ended, rep in ar.items():
        if ended not in br:
            db.execute(insert(PendingReport).values(player_id=pid, ended_at=from_ms(ended), report=rep))
    gone = [from_ms(e) for e in br if e not in ar]
    if gone:
        db.execute(delete(PendingReport).where(PendingReport.player_id == pid, PendingReport.ended_at.in_(gone)))
    db.flush()

    # --- titles (the ones of a deleted domain go with the domain row)
    have = {t["key"] for t in before.get("titles", [])}
    for t in after.get("titles", []):
        if t["key"] not in have:
            db.execute(
                insert(TitleEarned).values(
                    player_id=pid,
                    title_key=t["key"],
                    domain_id=uuid.UUID(t["domainId"]) if t.get("domainId") else None,
                    earned_at=from_ms(t["earnedAt"]),
                )
            )
    db.flush()

    # --- deletions last (deleting a domain also removes everything of it in the database)
    if removed_dailies:
        db.execute(delete(DailyQuest).where(DailyQuest.id.in_(removed_dailies)))
    if removed_specials:
        db.execute(delete(SpecialQuest).where(SpecialQuest.id.in_(removed_specials)))
    if removed_potions:
        db.execute(delete(Potion).where(Potion.id.in_(removed_potions)))
    if removed_domains:
        db.execute(delete(Domain).where(Domain.id.in_(removed_domains)))
        # day records whose every quest belonged to a deleted domain are now empty
        db.execute(
            delete(DayRecord).where(
                DayRecord.player_id == pid, ~exists().where(DayRecordQuest.day_record_id == DayRecord.id)
            )
        )
    db.flush()


# ---------------------------------------------------------------------------------------------------------------
# One request


Clock = Callable[[], int]
Rand = Callable[[], float]


def get_clock() -> Clock:
    """The time source (epoch ms). Tests replace this dependency to move time."""
    return lambda: int(time.time() * 1000)


def get_rand() -> Rand:
    """Chest rolls come from the operating system's random source. Tests replace this dependency."""
    return random.SystemRandom().random


@dataclass
class Ctx:
    """What an action may need besides the state."""

    db: Session
    player: Player
    now: int
    tz: tzinfo
    rand: Rand


def _zone(name: str | None) -> ZoneInfo | None:
    if not name:
        return None
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError, OSError):  # unknown or malformed zone names
        return None


class Runner:
    """Runs one action for one signed-in player."""

    def __init__(self, user_id: uuid.UUID, db: Session, clock: Clock, rand: Rand, tz_header: str | None):
        self.user_id, self.db, self.clock, self.rand, self.tz_header = user_id, db, clock, rand, tz_header

    def _lock(self) -> Player:
        """Lock the player's row for the whole request, so two devices can never end the same day twice. The first
        request of a new account creates the (blank) row."""
        self.db.execute(pg_insert(Player).values(id=self.user_id).on_conflict_do_nothing(index_elements=["id"]))
        return self.db.execute(
            select(Player).where(Player.id == self.user_id).with_for_update().execution_options(populate_existing=True)
        ).scalar_one()

    def run(self, action: Callable[[dict, Ctx], dict], *, catch: bool = True) -> dict:
        """action(state, ctx) returns {"state", "events"?, "error"?}. An error is answered as 422 and nothing is
        saved (the catch-up is simply done again on the next request)."""
        now = self.clock()
        player = self._lock()
        zone = _zone(self.tz_header)
        if zone and zone.key != player.timezone:
            player.timezone = zone.key
        tz = _zone(player.timezone) or ZoneInfo("UTC")

        before = load_state(self.db, player, now)
        g, events = before, []
        if catch and before["onboarded"]:
            cu = catch_up(before, now, tz)
            g = cu["state"]
            events = _summarise(before, g)
        g = {**g, "now": now}

        result = action(g, Ctx(self.db, player, now, tz, self.rand))
        if result.get("error"):
            raise HTTPException(422, result["error"])
        awarded = award_titles(result["state"], now)
        after = awarded["state"]
        persist(self.db, player, before, after)
        state = load_state(self.db, player, now)
        self.db.commit()
        out = {"state": state, "events": [*events, *result.get("events", []), *awarded["events"]]}
        if result.get("created") is not None:
            out["created"] = result["created"]
        return out


def _summarise(before: dict, after: dict) -> list[dict]:
    """The overlays for the days that ended while the player was away: one level / rank change for the whole gap
    (the Daily Reports themselves are in the state)."""
    lost = sum(
        -e["amount"] for e in after["xpLog"][len(before["xpLog"]) :] if e["source"] == "penalty" and e["amount"] < 0
    )
    return standing_events(before["domains"], after["domains"], lost)


def log_standing_change(before: dict, after_domains: list[dict], at: int) -> dict:
    """For actions that move the overall standing without a quest (adding a domain): events plus the rank log."""
    events = standing_events(before["domains"], after_domains)
    return {"events": events, "rankHistory": log_ranks(before, events, at)}


def get_runner(
    user_id: uuid.UUID = Depends(current_user_id),
    db: Session = Depends(get_db),
    clock: Clock = Depends(get_clock),
    rand: Rand = Depends(get_rand),
    x_timezone: str | None = Header(default=None),
) -> Runner:
    return Runner(user_id, db, clock, rand, x_timezone)


# ---------------------------------------------------------------------------------------------------------------
# Supabase admin (deleting the auth user)


class AuthAdminError(Exception):
    pass


class AuthAdmin:
    """Deletes a user in Supabase Auth with the server-side service key."""

    def __init__(self, settings: Settings):
        self.url = settings.supabase_url.rstrip("/")
        self.key = settings.supabase_service_key

    @property
    def configured(self) -> bool:
        return bool(self.url and self.key)

    def _headers(self) -> dict[str, str]:
        # New-style keys ("sb_secret_...") are not JWTs: they go in `apikey` only. Legacy service_role keys are JWTs
        # and are also sent as the bearer token.
        if self.key.startswith("sb_"):
            return {"apikey": self.key}
        return {"apikey": self.key, "Authorization": f"Bearer {self.key}"}

    def delete_user(self, user_id: uuid.UUID) -> None:
        try:
            r = httpx.delete(
                f"{self.url}/auth/v1/admin/users/{user_id}",
                headers=self._headers(),
                timeout=15,
            )
        except httpx.HTTPError as e:
            raise AuthAdminError(str(e)) from e
        if r.status_code not in (200, 204, 404):  # 404: already gone
            raise AuthAdminError(f"Supabase answered {r.status_code}")


def get_auth_admin(settings: Settings = Depends(get_settings)) -> AuthAdmin:
    return AuthAdmin(settings)
