"""Daily/special quest creation and the special quest contract flow. Port of src/lib/game/special.ts."""

from collections.abc import Callable

from app.game.history import log_ranks, log_xp
from app.game.quests import gain_main, gain_xp, standing_events
from app.game.ranks import eligibility, rank_for_level, roll_chest
from app.game.rules import (
    DAILY_RANKS,
    DAY_MS,
    RANK_ORDER,
    SPECIAL_DURATIONS,
    chest_range_for,
    special_xp_for,
)

MIN_NAME = 2
MAX_NAME = 40

IdFactory = Callable[[str], str]


def next_id(prefix: str, ids: list[str]) -> str:
    """The id style of the browser sample data ("q5", "s3"). The server passes uuids instead."""
    n = len(ids) + 1
    while f"{prefix}{n}" in ids:
        n += 1
    return f"{prefix}{n}"


def special_xp(rank: str, days: int) -> int:
    """XP a special quest pays when completed, and takes away when failed. Longer contracts pay a little more."""
    return special_xp_for(rank, days)


def special_ranks(g: dict, domain_id: str) -> list[dict]:
    """All six ranks with whether quests of that rank are open in this domain, and which one is the CHALLENGE.
    Each domain has its own rank (from its own level): that rank and below are open, plus one above."""
    d = next((x for x in g["domains"] if x["id"] == domain_id), None)
    e = eligibility(rank_for_level(d["level"])) if d else {"allowed": [], "challenge": None}
    return [
        {"rank": r, "open": r in e["allowed"] or e["challenge"] == r, "challenge": e["challenge"] == r}
        for r in RANK_ORDER
    ]


def daily_ranks(g: dict, domain_id: str) -> list[dict]:
    """Daily quests use ranks C, D and E, and only those the domain's rank allows."""
    return [r for r in special_ranks(g, domain_id) if r["rank"] in DAILY_RANKS]


def _rank_open(g: dict, domain_id: str, rank: str) -> bool:
    return any(r["rank"] == rank and r["open"] for r in special_ranks(g, domain_id))


def _has_domain(g: dict, domain_id: str) -> bool:
    return any(d["id"] == domain_id for d in g["domains"])


def _error(g: dict, message: str) -> dict:
    return {"state": g, "error": message}


def create_daily(g: dict, data: dict, new_id: IdFactory | None = None) -> dict:
    """data: {name, domainId, rank}. Returns {"state", "created"} or {"state", "error"}."""
    name = data["name"].strip()
    if len(name) < MIN_NAME:
        return _error(g, "Name is too short")
    if data["rank"] not in DAILY_RANKS:
        return _error(g, "Daily quests use ranks C, D and E")
    if not _has_domain(g, data["domainId"]):
        return _error(g, "Choose a domain")
    if not any(r["rank"] == data["rank"] and r["open"] for r in daily_ranks(g, data["domainId"])):
        return _error(g, "That rank is locked")
    qid = new_id("q") if new_id else next_id("q", [x["id"] for x in g["dailyQuests"]])
    q = {
        "id": qid,
        "name": name[:MAX_NAME],
        "domainId": data["domainId"],
        "rank": data["rank"],
        "done": False,
        "startsTomorrow": True,
    }
    return {"state": {**g, "dailyQuests": [*g["dailyQuests"], q]}, "created": q}


def create_special(g: dict, data: dict, new_id: IdFactory | None = None) -> dict:
    """data: {name, domainId, rank, days, note?}."""
    name = data["name"].strip()
    if len(name) < MIN_NAME:
        return _error(g, "Name is too short")
    if not _has_domain(g, data["domainId"]):
        return _error(g, "Choose a domain")
    if data["days"] not in SPECIAL_DURATIONS:
        return _error(g, "Choose a duration")
    if not _rank_open(g, data["domainId"], data["rank"]):
        return _error(g, "That rank is locked")
    qid = new_id("s") if new_id else next_id("s", [x["id"] for x in g["specialQuests"]])
    q = {
        "id": qid,
        "name": name[:MAX_NAME],
        "domainId": data["domainId"],
        "rank": data["rank"],
        "status": "inactive",
        "durationDays": data["days"],
        "deadlineAt": 0,
    }
    note = (data.get("note") or "").strip()
    if note:
        q["note"] = note
    return {"state": {**g, "specialQuests": [*g["specialQuests"], q]}, "created": q}


def _set_status(g: dict, qid: str, patch: dict) -> dict:
    return {**g, "specialQuests": [{**q, **patch} if q["id"] == qid else q for q in g["specialQuests"]]}


def accept_special(g: dict, qid: str, now: int) -> dict:
    """The player accepted the contract: the timer starts now. Only inactive quests can be accepted."""
    q = next((x for x in g["specialQuests"] if x["id"] == qid), None)
    if q is None or q["status"] != "inactive":
        return g
    return _set_status(g, qid, {"status": "active", "deadlineAt": now + q["durationDays"] * DAY_MS, "acceptedAt": now})


def _penalise(g: dict, q: dict, status: str, at: int) -> dict:
    """Failing a special quest (abandon or deadline) costs the same XP it would have paid."""
    xp = special_xp(q["rank"], q["durationDays"])
    domains = gain_xp(g["domains"], q["domainId"], -xp)
    main = gain_main(g["main"], g["domains"], q["domainId"], -xp)
    events = standing_events(g["main"], main, xp)
    state = {
        **_set_status(g, q["id"], {"status": status, "endedAt": at}),
        "domains": domains,
        "main": main,
        "xpLog": log_xp(
            g, domains, {"at": at, "domainId": q["domainId"], "source": "penalty", "name": q["name"], "amount": -xp}
        ),
        "rankHistory": log_ranks(g, events, at),
    }
    return {"state": state, "events": events}


def abandon_special(g: dict, qid: str, at: int) -> dict:
    q = next((x for x in g["specialQuests"] if x["id"] == qid), None)
    if q is None or q["status"] != "active":
        return {"state": g, "events": []}
    return _penalise(g, q, "abandoned", at)


def expire_specials(g: dict, now: int) -> dict:
    """Active quests whose deadline passed become overdue and the penalty is applied (once)."""
    state = g
    events: list[dict] = []
    for q in g["specialQuests"]:
        if q["status"] == "active" and q["deadlineAt"] > 0 and now > q["deadlineAt"]:
            r = _penalise(state, q, "overdue", q["deadlineAt"])
            state = r["state"]
            events.extend(r["events"])
    return {"state": state, "events": events}


def complete_special(g: dict, qid: str, now: int, rand: Callable[[], float]) -> dict:
    """Complete before the deadline: XP + a chest of Drachmae. Overlay order: chest, then level / rank changes."""
    q = next((x for x in g["specialQuests"] if x["id"] == qid), None)
    if q is None or q["status"] != "active" or now > q["deadlineAt"]:
        return {"state": g, "events": []}
    xp = special_xp(q["rank"], q["durationDays"])
    drachmae = roll_chest(q["rank"], q["durationDays"], rand)
    domains = gain_xp(g["domains"], q["domainId"], xp)
    main = gain_main(g["main"], g["domains"], q["domainId"], xp)
    lo, hi = chest_range_for(q["rank"], q["durationDays"])
    standing = standing_events(g["main"], main)
    state = {
        **_set_status(g, qid, {"status": "completed", "endedAt": now, "reward": drachmae}),
        "domains": domains,
        "main": main,
        "drachmae": g["drachmae"] + drachmae,
        "xpLog": log_xp(
            g, domains, {"at": now, "domainId": q["domainId"], "source": "special", "name": q["name"], "amount": xp}
        ),
        "rankHistory": log_ranks(g, standing, now),
    }
    events = [
        {
            "type": "chest",
            "questName": q["name"],
            "rank": q["rank"],
            "drachmae": drachmae,
            "xp": xp,
            "lo": lo,
            "hi": hi,
        },
        *standing,
    ]
    return {"state": state, "events": events}


def edit_special(g: dict, qid: str, data: dict) -> dict:
    """Edit a saved (inactive) quest. Not allowed after acceptance. The rank can go up, never down."""
    q = next((x for x in g["specialQuests"] if x["id"] == qid), None)
    if q is None or q["status"] != "inactive":
        return _error(g, "Only saved quests can be edited")
    name = data["name"].strip()
    if len(name) < MIN_NAME:
        return _error(g, "Name is too short")
    if not _has_domain(g, data["domainId"]):
        return _error(g, "Choose a domain")
    if data["days"] not in SPECIAL_DURATIONS:
        return _error(g, "Choose a duration")
    if not _rank_open(g, data["domainId"], data["rank"]):
        return _error(g, "That rank is locked")
    if RANK_ORDER.index(data["rank"]) < RANK_ORDER.index(q["rank"]):
        return _error(g, "Rank can not be lowered")
    nxt = {
        **q,
        "name": name[:MAX_NAME],
        "domainId": data["domainId"],
        "rank": data["rank"],
        "durationDays": data["days"],
    }
    return {"state": {**g, "specialQuests": [nxt if x["id"] == qid else x for x in g["specialQuests"]]}, "created": nxt}
