"""History written by actions (day records, XP log, rank changes). Port of src/lib/game/history.ts."""

from datetime import datetime, tzinfo


def date_key(ms: int, tz: tzinfo) -> str:
    """The player's local calendar day of a timestamp, "YYYY-MM-DD"."""
    return datetime.fromtimestamp(ms / 1000, tz).strftime("%Y-%m-%d")


def log_xp(g: dict, after: list[dict], e: dict) -> list[dict]:
    """Add one XP change to the log. `after` is the domain list once the change has been applied."""
    level = next((d["level"] for d in after if d["id"] == e["domainId"]), 1)
    return [*g["xpLog"], {**e, "levelAfter": level}]


def log_ranks(g: dict, events: list[dict], at: int) -> list[dict]:
    """Add the rank promotions and demotions among `events` to the rank history."""
    out = list(g["rankHistory"])
    for e in events:
        if e["type"] == "rankUp":
            out.append({"kind": "up", "from": e["from"], "to": e["to"], "at": at})
        if e["type"] == "rankDown":
            out.append({"kind": "down", "from": e["from"], "to": e["to"], "at": at})
    return out


def wipe_domain_history(g: dict, domain_id: str) -> dict:
    """Everything that belongs to a domain, removed from the history (used when a domain is deleted)."""
    days = []
    for r in g["days"]:
        quests = [q for q in r["quests"] if q["domainId"] != domain_id]
        if quests:
            days.append({**r, "quests": quests})
    return {"days": days, "xpLog": [e for e in g["xpLog"] if e["domainId"] != domain_id]}
