"""Parity: the Python rules must give exactly what the TypeScript rules gave for the same inputs.

tests/vectors/parity.json is written by `npm run parity:write` in the project root (src/lib/game/parity.test.ts).
Every case is a function name, a named input state, arguments, and the result TypeScript produced.
"""

import json
from datetime import UTC
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from app.game import levels, potions, profile, quests, ranks, special
from app.game import rules as R
from app.game.catch_up import catch_up
from app.game.day import day_end_locked, end_day, next_day_end_at, risk_state

VECTORS = json.loads((Path(__file__).parent / "vectors" / "parity.json").read_text(encoding="utf-8"))
STATES = VECTORS["states"]
TZ = ZoneInfo(VECTORS["tz"])


def _opt(a: list, i: int):
    return a[i] if len(a) > i else None


# name used in the vector file -> (state, args, tz) -> result
FUNCTIONS = {
    "xpToNextLevel": lambda g, a, tz: R.xp_to_next_level(a[0]),
    "specialXpFor": lambda g, a, tz: R.special_xp_for(a[0], a[1]),
    "chestRangeFor": lambda g, a, tz: list(R.chest_range_for(a[0], a[1])),
    "rankForLevel": lambda g, a, tz: ranks.rank_for_level(a[0]),
    "eligibility": lambda g, a, tz: ranks.eligibility(a[0]),
    "applyXp": lambda g, a, tz: levels.apply_xp(a[0], a[1]),
    "overallProgress": lambda g, a, tz: levels.overall_progress(a[0]),
    "overallLevel": lambda g, a, tz: levels.overall_level(a[0]),
    "levelProgress": lambda g, a, tz: levels.level_progress(a[0]),
    "rollChest": lambda g, a, tz: ranks.roll_chest(a[0], a[1], lambda: a[2]),
    "validPrice": lambda g, a, tz: potions.valid_price(a[0], a[1]),
    "gainXp": lambda g, a, tz: quests.gain_xp(g["domains"], a[0], a[1]),
    "standingEvents": lambda g, a, tz: quests.standing_events(a[0], a[1], a[2] if len(a) > 2 else 0),
    "mainShare": lambda g, a, tz: levels.main_share(g["domains"], a[0], a[1]),
    "mainShareList": lambda g, a, tz: levels.main_share(a[0], a[1], a[2]),
    "gainMain": lambda g, a, tz: quests.gain_main(g["main"], g["domains"], a[0], a[1]),
    "mainProgress": lambda g, a, tz: levels.main_progress(a[0]),
    "completeDaily": lambda g, a, tz: quests.complete_daily(g, a[0], a[1]),
    "specialRanks": lambda g, a, tz: special.special_ranks(g, a[0]),
    "dailyRanks": lambda g, a, tz: special.daily_ranks(g, a[0]),
    "createDaily": lambda g, a, tz: special.create_daily(g, a[0]),
    "createSpecial": lambda g, a, tz: special.create_special(g, a[0]),
    "acceptSpecial": lambda g, a, tz: special.accept_special(g, a[0], a[1]),
    "abandonSpecial": lambda g, a, tz: special.abandon_special(g, a[0], a[1]),
    "expireSpecials": lambda g, a, tz: special.expire_specials(g, a[0]),
    "completeSpecial": lambda g, a, tz: special.complete_special(g, a[0], a[1], lambda: a[2]),
    "editSpecial": lambda g, a, tz: special.edit_special(g, a[0], a[1]),
    "createPotion": lambda g, a, tz: potions.create_potion(g, a[0]),
    "editPotion": lambda g, a, tz: potions.edit_potion(g, a[0], a[1]),
    "deletePotion": lambda g, a, tz: potions.delete_potion(g, a[0]),
    "findPotion": lambda g, a, tz: potions.find_potion(g, a[0]),
    "buyPotion": lambda g, a, tz: potions.buy_potion(g, a[0]),
    "consumePotion": lambda g, a, tz: potions.consume_potion(g, a[0]),
    "addDomain": lambda g, a, tz: profile.add_domain(g, a[0]),
    "setDomainWeight": lambda g, a, tz: profile.set_domain_weight(g, a[0], a[1]),
    "scheduleDeleteDomain": lambda g, a, tz: profile.schedule_delete_domain(g, a[0]),
    "cancelDomainChange": lambda g, a, tz: profile.cancel_domain_change(g, a[0]),
    "applyDomainChanges": lambda g, a, tz: profile.apply_domain_changes(g),
    "domainsAfterChanges": lambda g, a, tz: profile.domains_after_changes(g),
    "deleteDomain": lambda g, a, tz: profile.delete_domain(g, a[0]),
    "validateIdentity": lambda g, a, tz: profile.validate_identity(a[0]),
    "updatePlayer": lambda g, a, tz: profile.update_player(g, a[0], _opt(a, 1)),
    "setDayEnd": lambda g, a, tz: profile.set_day_end(g, a[0], a[1]),
    "riskState": lambda g, a, tz: risk_state(g, a[0]),
    "dayEndLocked": lambda g, a, tz: day_end_locked(g, a[0]),
    "nextDayEndAt": lambda g, a, tz: next_day_end_at(a[0], a[1], tz),
    "endDay": lambda g, a, tz: end_day(g, tz),
    "catchUp": lambda g, a, tz: catch_up(g, a[0], tz),
}


def clean(v):
    """Drop None / missing values on both sides, so an absent key equals an explicit null."""
    if isinstance(v, dict):
        return {k: clean(x) for k, x in v.items() if x is not None}
    if isinstance(v, list | tuple):
        return [clean(x) for x in v]
    return v


def test_every_vector_function_is_ported():
    assert {c["fn"] for c in VECTORS["cases"]} <= set(FUNCTIONS)


def test_enough_cases():
    assert len(VECTORS["cases"]) > 600


@pytest.mark.parametrize(
    "case", VECTORS["cases"], ids=[f"{i}-{c['name']}"[:90] for i, c in enumerate(VECTORS["cases"])]
)
def test_matches_typescript(case):
    g = STATES[case["state"]] if case.get("state") else None
    tz = TZ if case.get("tz") else UTC
    got = FUNCTIONS[case["fn"]](g, case["args"], tz)
    assert clean(got) == clean(case["expected"])
