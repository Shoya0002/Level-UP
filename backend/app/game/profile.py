"""Domains, identity and the day-end setting. Port of src/lib/game/profile.ts."""

import math
import re
from collections.abc import Callable

from app.game.history import wipe_domain_history
from app.game.rules import DAY_END_LOCK_MS, WEIGHT_MAX, WEIGHT_MIN

MAX_NICKNAME = 15
MAX_DOMAIN_NAME = 20
# A new domain starts at level 1 with a middle weight.
NEW_DOMAIN_WEIGHT = 5

# The day can end at one of these local times ("HH:MM", 24h). 12:00 AM is the default.
DAY_END_OPTIONS = ("21:00", "22:00", "23:00", "00:00", "01:00", "02:00", "03:00", "04:00")


def _slug(s: str) -> str:
    return re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", s.lower())) or "domain"


def domain_name_taken(domains: list[dict], name: str, except_id: str | None = None) -> bool:
    return any(d["id"] != except_id and d["name"].strip().lower() == name.strip().lower() for d in domains)


def add_domain(g: dict, name: str, new_id: Callable[[], str] | None = None) -> dict:
    """A new domain starts at level 1 and counts at once (it can pull the overall level down)."""
    n = name.strip()[:MAX_DOMAIN_NAME]
    if len(n) == 0:
        return {"state": g, "error": "Enter a name"}
    if domain_name_taken(g["domains"], n):
        return {"state": g, "error": "That domain already exists"}
    if new_id:
        did = new_id()
    else:
        did = f"d-{_slug(n)}"
        i = 2
        while any(d["id"] == did for d in g["domains"]):
            did = f"d-{_slug(n)}-{i}"
            i += 1
    domain = {"id": did, "name": n, "weight": NEW_DOMAIN_WEIGHT, "level": 1, "xp": 0}
    return {"state": {**g, "domains": [*g["domains"], domain]}}


def _clamp_weight(w: float) -> int:
    return max(WEIGHT_MIN, min(WEIGHT_MAX, math.floor(w + 0.5)))


def pending_change(g: dict, domain_id: str) -> dict | None:
    """The scheduled change for a domain, if any."""
    return next((c for c in g["pendingDomainChanges"] if c["domainId"] == domain_id), None)


def _with_change(g: dict, c: dict) -> dict:
    return {**g, "pendingDomainChanges": [*[x for x in g["pendingDomainChanges"] if x["domainId"] != c["domainId"]], c]}


def cancel_domain_change(g: dict, domain_id: str) -> dict:
    return {**g, "pendingDomainChanges": [c for c in g["pendingDomainChanges"] if c["domainId"] != domain_id]}


def set_domain_weight(g: dict, domain_id: str, weight: float) -> dict:
    """A weight change is scheduled for the next day end (after that day's penalties), so it can not be used to
    dodge a demotion. Choosing the current weight again cancels the scheduled change. A domain that is scheduled
    for deletion keeps its schedule."""
    d = next((x for x in g["domains"] if x["id"] == domain_id), None)
    ch = pending_change(g, domain_id)
    if d is None or (ch and ch["kind"] == "delete"):
        return g
    w = _clamp_weight(weight)
    if w == d["weight"]:
        return cancel_domain_change(g, domain_id)
    return _with_change(g, {"domainId": domain_id, "kind": "weight", "weight": w})


def schedule_delete_domain(g: dict, domain_id: str) -> dict:
    """Schedule a domain for deletion at the next day end. At least one domain must stay."""
    if not any(d["id"] == domain_id for d in g["domains"]):
        return {"state": g}
    staying = [
        d
        for d in g["domains"]
        if d["id"] != domain_id and not ((c := pending_change(g, d["id"])) and c["kind"] == "delete")
    ]
    if len(staying) < 1:
        return {"state": g, "error": "At least one domain is required"}
    return {"state": _with_change(g, {"domainId": domain_id, "kind": "delete"})}


def delete_domain(g: dict, domain_id: str) -> dict:
    """Deleting a domain right now (used at the day end) wipes its quests, XP history, day records and
    special-quest log entries. At least one domain must stay."""
    if not any(d["id"] == domain_id for d in g["domains"]):
        return {"state": g}
    if len(g["domains"]) <= 1:
        return {"state": g, "error": "At least one domain is required"}
    hist = wipe_domain_history(g, domain_id)
    return {
        "state": {
            **g,
            "domains": [d for d in g["domains"] if d["id"] != domain_id],
            "dailyQuests": [q for q in g["dailyQuests"] if q["domainId"] != domain_id],
            "specialQuests": [q for q in g["specialQuests"] if q["domainId"] != domain_id],
            **hist,
        }
    }


def apply_domain_changes(g: dict) -> dict:
    """Apply every scheduled change now (called at the day end) and clear the schedule."""
    s = {**g, "pendingDomainChanges": []}
    for c in g["pendingDomainChanges"]:
        if not any(d["id"] == c["domainId"] for d in s["domains"]):
            continue
        if c["kind"] == "weight":
            s = {
                **s,
                "domains": [
                    {**d, "weight": _clamp_weight(c.get("weight") if c.get("weight") is not None else d["weight"])}
                    if d["id"] == c["domainId"]
                    else d
                    for d in s["domains"]
                ],
            }
        else:
            r = delete_domain(s, c["domainId"])
            if not r.get("error"):
                s = r["state"]
    return s


def domains_after_changes(g: dict) -> list[dict]:
    """The domains as they will be once the scheduled changes apply (for the "at day end" preview)."""
    return apply_domain_changes(g)["domains"]


_FLOAT = re.compile(r"^\s*[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?")


def parse_float(s: str) -> float:
    """JavaScript's parseFloat: the number at the start of the text, or NaN."""
    m = _FLOAT.match(s or "")
    return float(m.group(0)) if m else math.nan


def validate_identity(i: dict) -> dict:
    """Profile uses the same ranges as onboarding, plus a required nickname (1 to 15 characters).
    i: {nickname, realName, dateOfBirth, gender, weight, height} (weight and height are text, like the form)."""
    errors = {"nickname": "", "realName": "", "weight": "", "height": ""}
    if len(i["nickname"].strip()) == 0:
        errors["nickname"] = "ENTER A NICKNAME"
    if len(i["realName"].strip()) == 0:
        errors["realName"] = "ENTER YOUR NAME"
    w = parse_float(str(i["weight"]))
    h = parse_float(str(i["height"]))
    if not (20 <= w <= 400):
        errors["weight"] = "ENTER 20 TO 400 KG"
    if not (80 <= h <= 260):
        errors["height"] = "ENTER 80 TO 260 CM"
    return {"errors": errors, "valid": not any(errors.values())}


def update_player(g: dict, i: dict, avatar: dict | None = None) -> dict:
    if not validate_identity(i)["valid"]:
        return {"state": g, "error": "Check the highlighted fields"}
    player = {
        **g["player"],
        **(avatar or {}),
        "nickname": i["nickname"].strip()[:MAX_NICKNAME],
        "realName": i["realName"].strip(),
        "dateOfBirth": i["dateOfBirth"],
        "gender": i["gender"],
        "weightKg": parse_float(str(i["weight"])),
        "heightCm": parse_float(str(i["height"])),
    }
    return {"state": {**g, "player": player}}


def set_day_end(g: dict, hhmm: str, now: int) -> dict:
    """Choose a new day-end time. It is refused in the last hour of the day and starts with the next day."""
    if hhmm not in DAY_END_OPTIONS:
        return {"state": g, "error": "Choose a time from the list"}
    if g["dayEndsAt"] - now <= DAY_END_LOCK_MS:
        return {"state": g, "error": "Locked in the last hour of the day"}
    same = hhmm == g["settings"]["dayEnd"]
    settings = {k: v for k, v in g["settings"].items() if k != "nextDayEnd"}
    if not same:
        settings["nextDayEnd"] = hhmm
    return {"state": {**g, "settings": settings}}
