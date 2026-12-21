"""Levels and XP. Port of src/lib/game/levels.ts."""

import math

from app.game.rules import MAX_LEVEL, MIN_LEVEL, WEIGHT_MAX, WEIGHT_MIN, xp_to_next_level


def apply_xp(domain: dict, delta: int) -> dict:
    """Add (or remove, when negative) XP to a domain's {level, xp}. Carries leftovers across levels.
    Returns {"next": {"level", "xp"}, "levelDelta"}."""
    level, xp = domain["level"], domain["xp"]
    xp += delta
    while level < MAX_LEVEL and xp >= xp_to_next_level(level):
        xp -= xp_to_next_level(level)
        level += 1
    while xp < 0 and level > MIN_LEVEL:
        level -= 1
        xp += xp_to_next_level(level)
    if level >= MAX_LEVEL:
        xp = 0  # nothing above the cap
    if level <= MIN_LEVEL and xp < 0:
        xp = 0  # level 1 can not go lower
    return {"next": {"level": level, "xp": xp}, "levelDelta": level - domain["level"]}


def overall_progress(domains: list[dict]) -> dict:
    """Overall standing: weighted average of each domain's level plus its progress to the next one.
    Returns {"level", "xp", "need"}: the overall level, the XP inside it (the fractional part scaled to this
    level's XP need) and the XP it needs."""
    total_sum = 0.0
    total = 0
    for d in domains:
        w = min(WEIGHT_MAX, max(WEIGHT_MIN, d["weight"]))
        part = 0 if d["level"] >= MAX_LEVEL else (d.get("xp") or 0) / xp_to_next_level(d["level"])
        total_sum += (d["level"] + part) * w
        total += w
    if total == 0:
        return {"level": MIN_LEVEL, "xp": 0, "need": xp_to_next_level(MIN_LEVEL)}
    eff = min(MAX_LEVEL, max(MIN_LEVEL, total_sum / total))
    level = min(MAX_LEVEL, math.floor(eff))
    need = xp_to_next_level(level)
    # round half up, like JavaScript's Math.round (Python's round() rounds half to even)
    xp = 0 if level >= MAX_LEVEL else min(need - 1, math.floor((eff - level) * need + 0.5))
    return {"level": level, "xp": xp, "need": need}


def overall_level(domains: list[dict]) -> int:
    return overall_progress(domains)["level"]


def main_progress(m: dict) -> dict:
    """The main level (its own XP pool) with the XP its next level needs: {"level", "xp", "need"}."""
    level = m["level"]
    return {"level": level, "xp": 0 if level >= MAX_LEVEL else m["xp"], "need": xp_to_next_level(level)}


def _clamp_weight(w: float) -> int:
    return min(WEIGHT_MAX, max(WEIGHT_MIN, math.floor(w + 0.5)))


def main_share(domains: list[dict], domain_id: str, delta: int) -> int:
    """XP the main level gets when a domain gains (or, negative, loses) `delta`: scaled by that domain's weight
    against the average weight, so with equal weights it is exactly `delta`. Rounded half away from zero in whole
    numbers (no float drift between the two implementations), so a penalty takes back exactly what the reward gave."""
    d = next((x for x in domains if x["id"] == domain_id), None)
    if d is None or delta == 0:
        return 0
    total = sum(_clamp_weight(x["weight"]) for x in domains)
    num = abs(delta) * _clamp_weight(d["weight"]) * len(domains)
    share = (2 * num + total) // (2 * total)
    return -share if delta < 0 else share


def main_from_domains(domains: list[dict]) -> dict:
    """The weighted average of the domains as a main level. Only seeds the pool (players from before it existed)."""
    o = overall_progress(domains)
    return {"level": o["level"], "xp": o["xp"]}


def level_progress(domain: dict) -> float:
    """0..1 share of the current level already earned."""
    if domain["level"] >= MAX_LEVEL:
        return 1
    return domain["xp"] / xp_to_next_level(domain["level"])
