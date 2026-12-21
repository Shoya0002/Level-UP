"""Daily quests and XP movement. Port of src/lib/game/quests.ts."""

from app.game.history import log_ranks, log_xp
from app.game.levels import apply_xp, main_progress, main_share
from app.game.ranks import rank_for_level
from app.game.rules import DAILY_DRACHMAE, DAILY_XP, RANK_ORDER


def active_dailies(g: dict) -> list[dict]:
    """Daily quests that count today (new ones start tomorrow)."""
    return [q for q in g["dailyQuests"] if not q.get("startsTomorrow")]


def pending_dailies(g: dict) -> list[dict]:
    return [q for q in active_dailies(g) if not q["done"]]


def daily_xp(q: dict) -> int:
    return DAILY_XP.get(q["rank"], 0)


def xp_at_stake(g: dict) -> int:
    """XP the player could lose if every pending daily quest is failed."""
    return sum(daily_xp(q) for q in pending_dailies(g))


def standing_events(before: dict, after: dict, lost: int = 0) -> list[dict]:
    """Main level / rank events caused by the main level ({"level", "xp"}) moving from `before` to `after`."""
    b = main_progress(before)
    a = main_progress(after)
    events: list[dict] = []
    if a["level"] > b["level"]:
        events.append({"type": "levelUp", "from": b["level"], "to": a["level"], "nextAt": a["need"]})
    if a["level"] < b["level"]:
        events.append({"type": "levelDown", "from": b["level"], "to": a["level"], "lost": lost})
    rb = rank_for_level(b["level"])
    ra = rank_for_level(a["level"])
    if RANK_ORDER.index(ra) > RANK_ORDER.index(rb):
        events.append({"type": "rankUp", "from": rb, "to": ra})
    if RANK_ORDER.index(ra) < RANK_ORDER.index(rb):
        events.append({"type": "rankDown", "from": rb, "to": ra})
    return events


def gain_xp(domains: list[dict], domain_id: str, delta: int) -> list[dict]:
    """Add (or, when negative, take away) XP in one domain. A card that says +50 gives that domain exactly +50.
    The main level moves separately, with gain_main."""
    if not any(x["id"] == domain_id for x in domains):
        return domains
    return [
        {**x, **apply_xp({"level": x["level"], "xp": x["xp"]}, delta)["next"]} if x["id"] == domain_id else x
        for x in domains
    ]


def gain_main(main: dict, domains: list[dict], domain_id: str, delta: int) -> dict:
    """The main level's share of XP earned (or lost) in a domain: see main_share."""
    return apply_xp(main, main_share(domains, domain_id, delta))["next"]


def complete_daily(g: dict, quest_id: str, at: int) -> dict:
    """The player completed a daily quest (after the 1.2 s press-and-hold). Returns {"state", "events"}."""
    q = next((x for x in g["dailyQuests"] if x["id"] == quest_id), None)
    if q is None or q["done"] or q.get("startsTomorrow"):
        return {"state": g, "events": []}
    xp = daily_xp(q)
    drachmae = DAILY_DRACHMAE.get(q["rank"], 0)
    before = main_progress(g["main"])
    domains = gain_xp(g["domains"], q["domainId"], xp)
    main = gain_main(g["main"], g["domains"], q["domainId"], xp)
    after = main_progress(main)
    leveled = after["level"] > before["level"]
    domain_name = next((d["name"] for d in g["domains"] if d["id"] == q["domainId"]), "")
    xp_to = before["need"] if leveled else after["xp"]
    events = [
        {
            "type": "questComplete",
            "questName": q["name"],
            "domainName": domain_name,
            "rank": q["rank"],
            "xp": xp,
            "drachmae": drachmae,
            "xpFrom": before["xp"],
            "xpTo": xp_to,
            "xpMax": before["need"],
            "toNext": max(0, before["need"] - xp_to),
            "nextLevel": before["level"] + 1,
        },
        *standing_events(g["main"], main),
    ]
    state = {
        **g,
        "domains": domains,
        "main": main,
        "drachmae": g["drachmae"] + drachmae,
        "dailyQuests": [{**x, "done": True} if x["id"] == quest_id else x for x in g["dailyQuests"]],
        "xpLog": log_xp(
            g, domains, {"at": at, "domainId": q["domainId"], "source": "daily", "name": q["name"], "amount": xp}
        ),
        "rankHistory": log_ranks(g, events, at),
    }
    return {"state": state, "events": events}
