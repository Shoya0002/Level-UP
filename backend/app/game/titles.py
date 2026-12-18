"""Titles: earned once, kept for good, checked after every action and every day end (backend-logic.md section 8).

The rules here are pure. `award_titles` looks at the state and returns the titles that are newly earned; the service
layer (app/service.py) stores them and tells the browser with a `titleAcquired` event. The state carries
`titles` (earned entries, oldest first) and `equippedTitle` (a key or None)."""

from app.game.levels import overall_progress
from app.game.ranks import rank_for_level
from app.game.rules import RANK_ORDER

# key -> (name, how it is earned). `{domain}` is filled in with the domain's name.
STREAKS = [
    ("awakened", 1, "Awakened"),
    ("unbroken", 7, "Unbroken"),
    ("iron_will", 30, "Iron Will"),
    ("relentless", 100, "Relentless"),
    ("eternal_flame", 365, "Eternal Flame"),
]
RANK_TITLES = {
    "D": "Sworn Warrior",
    "C": "Knight of Discipline",
    "B": "Crowned",
    "A": "Sovereign",
    "S": "Shadow Ascendant",
}
COUNTS = [("veteran", 10, "Veteran"), ("warlord", 50, "Warlord")]


def _catalog() -> dict[str, tuple[str, str]]:
    c: dict[str, tuple[str, str]] = {}
    for key, n, name in STREAKS:
        c[key] = (
            name,
            "Finish every daily quest on your first day." if n == 1 else f"Finish every daily quest {n} days in a row.",
        )
    for rank, name in RANK_TITLES.items():
        c[f"rank:{rank}"] = (name, f"Reach {rank}-rank overall.")
    c["apex"] = ("Apex", "Reach overall level 100.")
    for rank in RANK_ORDER:
        c[f"proven:{rank}"] = (f"Proven: {rank}-Rank", f"Clear your first {rank}-rank special quest.")
    for key, n, name in COUNTS:
        c[key] = (name, f"Clear {n} special quests.")
    c["long_haul"] = ("Long Haul", "Complete a 30-day special quest.")
    c["risen"] = ("Risen", "Win back a rank you lost.")
    c["phoenix"] = ("Phoenix", "Finish 7 perfect days in a row right after a failed day.")
    return c


CATALOG = _catalog()


def describe(key: str, domain_name: str | None = None) -> tuple[str, str]:
    """(name, how it is earned) of a title key. Domain titles are "adept:<id>" and "master:<id>"."""
    kind, _, _dom = key.partition(":")
    if kind == "adept":
        d = domain_name or "a domain"
        return (f"Adept of {d}", f"Take {d} to level 50.")
    if kind == "master":
        d = domain_name or "a domain"
        return (f"Master of {d}", f"Take {d} to level 100.")
    return CATALOG.get(key, (key, ""))


def _day_kind(day: dict) -> str | None:
    """ "perfect", "failed" or "partial" for an ended day. A day with no quests neither counts nor breaks a streak."""
    qs = day["quests"]
    if not qs:
        return None
    done = sum(1 for q in qs if q["done"])
    return "perfect" if done == len(qs) else "failed" if done == 0 else "partial"


def _streaks(days: list[dict]) -> tuple[int, bool]:
    """(longest run of perfect days, whether a run of 7+ perfect days followed a failed day)."""
    kinds = [k for k in (_day_kind(d) for d in days) if k]
    best = run = 0
    phoenix = False
    after_fail = False  # the run so far started right after a failed day
    prev = None
    for k in kinds:
        if k == "perfect":
            if run == 0:
                after_fail = prev == "failed"
            run += 1
            best = max(best, run)
            if after_fail and run >= 7:
                phoenix = True
        else:
            run = 0
        prev = k
    return best, phoenix


def _risen(history: list[dict]) -> bool:
    for i, h in enumerate(history):
        if h["kind"] == "down" and any(x["kind"] == "up" and x["to"] == h["from"] for x in history[i + 1 :]):
            return True
    return False


def earned_keys(g: dict) -> list[str]:
    """Every title the state qualifies for, in a stable order."""
    keys: list[str] = []
    best, phoenix = _streaks(g["days"])
    keys += [k for k, n, _ in STREAKS if best >= n]
    if phoenix:
        keys.append("phoenix")

    overall = overall_progress(g["domains"])["level"]
    i = RANK_ORDER.index(rank_for_level(overall))
    keys += [f"rank:{r}" for r in RANK_ORDER[1 : i + 1]]
    if overall >= 100:
        keys.append("apex")
    for d in g["domains"]:
        if d["level"] >= 50:
            keys.append(f"adept:{d['id']}")
        if d["level"] >= 100:
            keys.append(f"master:{d['id']}")

    cleared = [q for q in g["specialQuests"] if q["status"] == "completed"]
    keys += [f"proven:{r}" for r in RANK_ORDER if any(q["rank"] == r for q in cleared)]
    keys += [k for k, n, _ in COUNTS if len(cleared) >= n]
    if any(q["durationDays"] >= 30 for q in cleared):
        keys.append("long_haul")
    if _risen(g["rankHistory"]):
        keys.append("risen")
    return keys


def award_titles(g: dict, now: int) -> dict:
    """Add the newly earned titles to the state. Titles of deleted domains are dropped first, and an equipped title
    that no longer exists is unequipped. Returns {"state", "events"} (one titleAcquired event per new title)."""
    if not g.get("onboarded"):
        return {"state": {"titles": [], "equippedTitle": None, **g}, "events": []}
    ids = {d["id"] for d in g["domains"]}
    have = [t for t in g.get("titles", []) if t.get("domainId") is None or t["domainId"] in ids]
    owned = {t["key"] for t in have}
    names = {d["id"]: d["name"] for d in g["domains"]}
    events, added = [], []
    for key in earned_keys(g):
        if key in owned:
            continue
        dom = key.partition(":")[2] if key.partition(":")[0] in ("adept", "master") else None
        name, line = describe(key, names.get(dom) if dom else None)
        added.append({"key": key, "name": name, "line": line, "earnedAt": now, **({"domainId": dom} if dom else {})})
        events.append({"type": "titleAcquired", "key": key, "name": name, "line": line})
    titles = [*have, *added]
    equipped = g.get("equippedTitle")
    if equipped not in {t["key"] for t in titles}:
        equipped = None
    return {"state": {**g, "titles": titles, "equippedTitle": equipped}, "events": events}
