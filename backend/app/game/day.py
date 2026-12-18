"""The day: risk, the day-end lock and ending a day. Port of src/lib/game/day.ts."""

from datetime import datetime, timedelta, tzinfo

from app.game.history import date_key, log_ranks, log_xp
from app.game.levels import overall_progress
from app.game.profile import apply_domain_changes
from app.game.quests import active_dailies, daily_xp, gain_xp, pending_dailies, standing_events, xp_at_stake
from app.game.rules import AMBER_WINDOW_MS, DAILY_DRACHMAE, DAY_END_LOCK_MS, DAY_MS


def next_day_end_at(after: int, hhmm: str, tz: tzinfo) -> int:
    """The first moment at "HH:MM" local time (in the player's timezone) that is at least 12 hours after `after`
    (so a day is never absurdly short)."""
    h, m = (int(x) for x in hhmm.split(":"))
    d = datetime.fromtimestamp(after / 1000, tz).replace(hour=h, minute=m, second=0, microsecond=0)
    # wall-clock days, like JavaScript's setDate: the local time stays the same across daylight saving changes
    while _ms(d) < after + 12 * 60 * 60 * 1000:
        d = d + timedelta(days=1)
    return _ms(d)


def _ms(d: datetime) -> int:
    return round(d.timestamp() * 1000)


def risk_state(g: dict, now: int) -> dict:
    """amber: under 2 h left and XP at stake. red: failing every pending daily would drop the overall level.
    Returns {"tone", "riskXp", "lowerLevel"}."""
    risk_xp = xp_at_stake(g)
    overall = overall_progress(g["domains"])
    if risk_xp == 0 or g["dayEndsAt"] - now > AMBER_WINDOW_MS:
        return {"tone": "none", "riskXp": risk_xp, "lowerLevel": max(1, overall["level"] - 1)}
    # Play the penalties on a copy, so the warning is exact: it is red only when the overall level really would fall.
    after = g["domains"]
    for q in pending_dailies(g):
        after = gain_xp(after, q["domainId"], -daily_xp(q))
    lower = overall_progress(after)["level"]
    if lower < overall["level"]:
        return {"tone": "red", "riskXp": risk_xp, "lowerLevel": lower}
    return {"tone": "amber", "riskXp": risk_xp, "lowerLevel": overall["level"]}


def day_end_locked(g: dict, now: int) -> bool:
    """The day-end setting is locked during the last hour of the day."""
    return g["dayEndsAt"] - now <= DAY_END_LOCK_MS


def end_day(g: dict, tz: tzinfo) -> dict:
    """The day is over: failed quests cost XP, a report is queued, scheduled domain changes land, and the next day
    starts with a clean list. Returns {"state", "events"}."""
    quests = active_dailies(g)
    domains = g["domains"]
    gained = 0
    lost = 0
    drachmae = 0
    xp_log = g["xpLog"]
    for q in quests:
        xp = daily_xp(q)
        if q["done"]:
            gained += xp
            drachmae += DAILY_DRACHMAE.get(q["rank"], 0)
        else:
            lost += xp
            domains = gain_xp(domains, q["domainId"], -xp)
            xp_log = log_xp(
                {**g, "xpLog": xp_log},
                domains,
                {
                    "at": g["dayEndsAt"],
                    "domainId": q["domainId"],
                    "source": "penalty",
                    "name": q["name"],
                    "amount": -xp,
                },
            )
    done = sum(1 for q in quests if q["done"])
    # Scheduled weight changes and deletions land after the day's penalties, so they can not dodge a demotion.
    changed = apply_domain_changes({**g, "domains": domains, "xpLog": xp_log})
    final_domains = changed["domains"]
    after = overall_progress(final_domains)
    # Report the penalties first, then whatever the scheduled changes did on top (a reweight can not hide a demotion).
    events = [*standing_events(g["domains"], domains, lost), *standing_events(domains, final_domains)]
    # A day-end time chosen today starts now: it sets the end of the new day, and then it is the normal time.
    next_day_end = g["settings"].get("nextDayEnd")
    next_end = next_day_end_at(g["dayEndsAt"], next_day_end, tz) if next_day_end else g["dayEndsAt"] + DAY_MS
    if next_day_end:
        settings = {**{k: v for k, v in g["settings"].items() if k != "nextDayEnd"}, "dayEnd": next_day_end}
    else:
        settings = g["settings"]
    record = [q for q in quests if any(d["id"] == q["domainId"] for d in final_domains)]
    days = changed["days"]
    if record:
        days = [
            *days,
            {
                "date": date_key(g["dayEndsAt"] - 1, tz),
                "quests": [
                    {
                        "name": q["name"],
                        "rank": q["rank"],
                        "domainId": q["domainId"],
                        "done": q["done"],
                        "xp": daily_xp(q),
                    }
                    for q in record
                ],
            },
        ]
    nxt = {
        **changed,
        "settings": settings,
        "days": days,
        "rankHistory": log_ranks(g, events, g["dayEndsAt"]),
        "dayStart": after,
        "dayEndsAt": next_end,
        "dailyQuests": [{**q, "done": False, "startsTomorrow": False} for q in changed["dailyQuests"]],
        # expired special quests move to history at the next day end
        "specialQuests": [
            {**q, "status": "failed"} if q["status"] == "overdue" else q for q in changed["specialQuests"]
        ],
    }
    if not quests:
        return {"state": nxt, "events": events}
    report = {
        "kind": "perfect" if done == len(quests) else "failed" if done == 0 else "partial",
        "endedAt": g["dayEndsAt"],
        "rows": [{"name": q["name"], "rank": q["rank"], "xp": daily_xp(q), "done": q["done"]} for q in quests],
        "done": done,
        "total": len(quests),
        "xpNet": gained - lost,
        "drachmae": drachmae,
        "before": g["dayStart"],
        "after": after,
        "dayStake": sum(daily_xp(q) for q in quests),
    }
    return {"state": {**nxt, "pendingReports": [*nxt["pendingReports"], report]}, "events": events}
