"""Rules tests that only make sense on the server: the agreed numbers, catch-up over several missed days,
daylight saving, and that no rule changes its input."""

import copy
import json
from datetime import UTC, datetime
from decimal import ROUND_HALF_UP, Decimal, localcontext
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from app.game import quests, special
from app.game import rules as R
from app.game.catch_up import catch_up
from app.game.day import end_day, next_day_end_at
from app.game.history import date_key
from app.game.levels import overall_progress
from app.game.ranks import rank_for_level

VECTORS = json.loads((Path(__file__).parent / "vectors" / "parity.json").read_text(encoding="utf-8"))
NOW = VECTORS["now"]
DAY = R.DAY_MS
KOLKATA = ZoneInfo("Asia/Kolkata")
NEW_YORK = ZoneInfo("America/New_York")


def state(name: str = "default") -> dict:
    return copy.deepcopy(VECTORS["states"][name])


def ms(y, mo, d, h=0, mi=0, tz=UTC) -> int:
    return round(datetime(y, mo, d, h, mi, tzinfo=tz).timestamp() * 1000)


# ---- the agreed numbers --------------------------------------------------------------------------------------------


def test_xp_table_is_the_agreed_formula_exactly():
    with localcontext() as ctx:
        ctx.prec = 60
        for level in range(1, 100):
            exact = Decimal(100) * Decimal("1.06") ** level * min(Decimal(1), Decimal("0.3") + Decimal("0.07") * level)
            assert R.xp_to_next_level(level) == int(exact.quantize(Decimal(1), rounding=ROUND_HALF_UP)), level


def test_xp_curve_landmarks():
    assert [R.xp_to_next_level(n) for n in (1, 2, 5, 10, 14, 25, 45, 65, 85, 99)] == [
        39,
        49,
        87,
        179,
        226,
        429,
        1376,
        4414,
        14158,
        32010,
    ]
    assert sum(R.xp_to_next_level(n) for n in range(1, 100)) == 563_344
    assert all(R.xp_to_next_level(n) < R.xp_to_next_level(n + 1) for n in range(1, 99))  # always harder


def test_rank_bands():
    edges = {1: "E", 5: "E", 6: "D", 15: "D", 16: "C", 30: "C", 31: "B", 50: "B", 51: "A", 75: "A", 76: "S", 100: "S"}
    assert {lvl: rank_for_level(lvl) for lvl in edges} == edges


def test_quest_rewards():
    assert R.DAILY_XP == {"E": 15, "D": 30, "C": 50}
    assert R.DAILY_DRACHMAE == {"E": 6, "D": 9, "C": 12}
    assert R.SPECIAL_DURATIONS == (1, 3, 7, 14, 30)
    assert [R.special_xp_for("S", d) for d in R.SPECIAL_DURATIONS] == [7000, 7350, 7700, 8400, 9100]
    assert [R.special_xp_for("D", d) for d in R.SPECIAL_DURATIONS] == [250, 263, 275, 300, 325]  # 262.5 rounds up
    assert R.chest_range_for("C", 30) == (78, 156)
    assert R.chest_range_for("E", 1) == (15, 35)


def test_failing_costs_what_winning_pays():
    g = state()
    q = next(x for x in g["dailyQuests"] if x["id"] == "q1")  # rank C, not done
    won = quests.complete_daily(g, "q1", NOW)["state"]
    lost = end_day(g, UTC)["state"]
    fit = lambda s: next(d for d in s["domains"] if d["id"] == "d-fit")
    assert fit(won)["xp"] - fit(g)["xp"] == R.DAILY_XP[q["rank"]]
    assert fit(g)["xp"] - fit(lost)["xp"] == R.DAILY_XP[q["rank"]]  # the same 50 comes off (70 -> 20)


# ---- nothing is changed in place -------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "act",
    [
        lambda g: end_day(g, KOLKATA),
        lambda g: catch_up(g, g["dayEndsAt"] + 3 * DAY, KOLKATA),
        lambda g: quests.complete_daily(g, "q1", NOW),
        lambda g: special.complete_special(g, "s2", NOW, lambda: 0.5),
        lambda g: special.abandon_special(g, "s2", NOW),
        lambda g: special.expire_specials(g, NOW + 40 * DAY),
        lambda g: special.create_special(g, {"name": "New one", "domainId": "d-car", "rank": "B", "days": 7}),
    ],
)
def test_rules_never_change_their_input(act):
    g = state()
    before = copy.deepcopy(g)
    act(g)
    assert g == before


# ---- catch-up --------------------------------------------------------------------------------------------------------


def test_nothing_to_catch_up_when_the_day_has_not_ended():
    g = state()
    r = catch_up(g, NOW, KOLKATA)
    assert r["daysEnded"] == 0 and r["state"] == g and r["events"] == []


def test_a_player_who_has_not_onboarded_is_left_alone():
    g = state("newPlayer")
    assert catch_up(g, g["dayEndsAt"] + 5 * DAY, KOLKATA)["state"] == g


def test_every_missed_day_is_a_fully_failed_day():
    g = state("default")
    stake = sum(quests.daily_xp(q) for q in g["dailyQuests"])  # all four dailies, 125 XP
    now = g["dayEndsAt"] + 2 * DAY + 3600_000  # three day ends have passed
    r = catch_up(g, now, KOLKATA)
    s = r["state"]
    assert r["daysEnded"] == 3
    assert s["dayEndsAt"] == g["dayEndsAt"] + 3 * DAY and s["dayEndsAt"] > now
    # day 1 has Inbox zero done (a partial day); days 2 and 3 are failed outright, each with the full penalty
    assert [p["kind"] for p in s["pendingReports"]] == ["partial", "failed", "failed"]
    assert [p["xpNet"] for p in s["pendingReports"]] == [15 - 110, -stake, -stake]
    assert [p["endedAt"] for p in s["pendingReports"]] == [
        g["dayEndsAt"],
        g["dayEndsAt"] + DAY,
        g["dayEndsAt"] + 2 * DAY,
    ]
    dates = [d["date"] for d in s["days"][-3:]]
    assert dates == sorted(set(dates)) and len(dates) == 3  # three consecutive, distinct days on the grid
    penalties = [e for e in s["xpLog"] if e["source"] == "penalty" and e["at"] > g["dayEndsAt"] - 1]
    assert sum(e["amount"] for e in penalties) == -(110 + stake + stake)


def test_catch_up_twice_changes_nothing():
    g = state()
    once = catch_up(g, g["dayEndsAt"] + 2 * DAY, KOLKATA)["state"]
    again = catch_up(once, g["dayEndsAt"] + 2 * DAY, KOLKATA)
    assert again["daysEnded"] == 0 and again["state"] == once


def test_a_long_absence_can_cost_several_levels():
    g = state("redFailed")  # every domain level 14, three dailies pending (110 XP a day)
    r = catch_up(g, g["dayEndsAt"] + 29 * DAY, KOLKATA)
    assert r["daysEnded"] == 30
    assert overall_progress(r["state"]["domains"])["level"] < 14
    assert len(r["state"]["pendingReports"]) == 30
    assert sum(1 for e in r["events"] if e["type"] == "levelDown") >= 2  # more than one level lost along the way


def test_a_special_quest_that_runs_out_mid_gap_is_penalised_once_and_then_moves_to_history():
    g = state("gap")  # s1 (rank C, 14 days) ends half a day after the first day end
    s1 = next(q for q in g["specialQuests"] if q["id"] == "s1")
    r = catch_up(g, g["dayEndsAt"] + 2 * DAY + 3600_000, KOLKATA)
    out = next(q for q in r["state"]["specialQuests"] if q["id"] == "s1")
    assert out["status"] == "failed" and out["endedAt"] == s1["deadlineAt"]
    penalties = [e for e in r["state"]["xpLog"] if e["name"] == s1["name"]]
    assert [e["amount"] for e in penalties] == [-R.special_xp_for("C", 14)]  # once, not once per day


def test_a_pending_day_end_change_applies_at_the_first_missed_day_end_only():
    g = state("nextDayEnd")  # day end 00:00, 22:00 waiting
    r = catch_up(g, g["dayEndsAt"] + 2 * DAY, KOLKATA)
    s = r["state"]
    assert s["settings"]["dayEnd"] == "22:00" and "nextDayEnd" not in s["settings"]
    ends = [p["endedAt"] for p in s["pendingReports"]]
    assert ends[0] == g["dayEndsAt"]
    for e in ends[1:]:
        assert datetime.fromtimestamp(e / 1000, KOLKATA).strftime("%H:%M") == "22:00"


# ---- time zones ------------------------------------------------------------------------------------------------------


def test_the_day_is_the_players_own_local_day():
    just_before_midnight_utc = ms(2026, 12, 17, 23, 30)  # 05:00 the next morning in India
    assert date_key(just_before_midnight_utc, UTC) == "2026-12-17"
    assert date_key(just_before_midnight_utc, KOLKATA) == "2026-12-18"


def test_day_end_keeps_the_same_wall_clock_time_across_daylight_saving():
    # New York, clocks go forward on 2024-03-10: the day from 03-09 to 03-10 is 23 hours long, the end is still midnight
    after = ms(2024, 3, 9, 5, 0)  # midnight on 03-09 in New York (EST, UTC-5)
    end = next_day_end_at(after, "00:00", NEW_YORK)
    assert datetime.fromtimestamp(end / 1000, NEW_YORK).strftime("%Y-%m-%d %H:%M") == "2024-03-10 00:00"
    nxt = next_day_end_at(end, "00:00", NEW_YORK)
    assert datetime.fromtimestamp(nxt / 1000, NEW_YORK).strftime("%Y-%m-%d %H:%M") == "2024-03-11 00:00"
    assert nxt - end == 23 * 3600_000  # the short day


def test_a_day_end_inside_the_missing_hour_moves_to_the_next_valid_time():
    # 02:00 does not exist on 2024-03-10 in New York. It resolves to 03:00 EDT (07:00 UTC), as the browser does.
    after = ms(2024, 3, 9, 12, 0)
    assert next_day_end_at(after, "02:00", NEW_YORK) == ms(2024, 3, 10, 7, 0)


def test_a_day_is_never_shorter_than_twelve_hours():
    after = ms(2026, 12, 17, 0, 0, KOLKATA)
    assert next_day_end_at(after, "00:00", KOLKATA) - after >= 12 * 3600_000
    assert next_day_end_at(after + 11 * 3600_000, "00:00", KOLKATA) - (after + 11 * 3600_000) >= 12 * 3600_000


# ---- pacing (the timelines you approved in the brainstorm) -----------------------------------------------------------


def _days_to_reach(daily_per_day: int, special_every: int) -> dict[int, int]:
    """One domain: `daily_per_day` dailies a day at the best daily rank it allows, and a 7-day special at its own rank
    every `special_every` days. Day count to reach each rank-band start and level 100."""
    from app.game.levels import apply_xp

    level, xp, day = 1, 0, 0
    reached: dict[int, int] = {}
    marks = {6, 16, 31, 51, 76, 100}
    while level < 100 and day < 6000:
        day += 1
        rank = rank_for_level(level)
        daily_rank = rank if rank in R.DAILY_XP else "C"
        gain = daily_per_day * R.DAILY_XP[daily_rank]
        if day % special_every == 0:
            gain += R.special_xp_for(rank, 7)
        nxt = apply_xp({"level": level, "xp": xp}, gain)["next"]
        level, xp = nxt["level"], nxt["xp"]
        for m in marks:
            if level >= m and m not in reached:
                reached[m] = day
    return reached


def test_consistent_player_pacing():
    d = _days_to_reach(2, 7)
    assert d[6] <= 10  # Warrior in about a week
    assert 20 <= d[16] <= 40  # Knight in about 4 weeks
    assert 1.5 * 30 <= d[31] <= 2.7 * 30  # King in about 2 months
    assert 4 * 30 <= d[51] <= 5.5 * 30  # Monarch in about 4.6 months
    assert 10 * 30 <= d[76] <= 12.5 * 30  # Shadow Monarch in about 11 months
    assert 21 * 30 <= d[100] <= 25 * 30  # level 100 in about 2 years


def test_casual_player_is_roughly_twice_as_slow():
    c, k = _days_to_reach(1, 14), _days_to_reach(2, 7)
    assert 1.6 <= c[76] / k[76] <= 2.2
    assert 1.6 <= c[100] / k[100] <= 2.2
