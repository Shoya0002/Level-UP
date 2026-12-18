"""Ranks and eligibility. Port of src/lib/game/ranks.ts."""

import math
from collections.abc import Callable

from app.game.rules import RANK_ORDER, RANKS, chest_range_for


def rank_for_level(level: int) -> str:
    for rank in RANK_ORDER:
        if level <= RANKS[rank][2]:
            return rank
    return "S"


def rank_title(rank: str) -> str:
    return RANKS[rank][0]


def eligibility(player_rank: str) -> dict:
    """Own rank and below are allowed, the one rank above is the CHALLENGE, the rest are locked."""
    i = RANK_ORDER.index(player_rank)
    return {
        "allowed": list(RANK_ORDER[: i + 1]),
        "challenge": RANK_ORDER[i + 1] if i + 1 < len(RANK_ORDER) else None,
        "locked": list(RANK_ORDER[i + 2 :]),
    }


def roll_chest(rank: str, days: int, rand: Callable[[], float]) -> int:
    """Roll a chest for a quest of this rank and duration. `rand` returns a number in [0, 1)."""
    lo, hi = chest_range_for(rank, days)
    return lo + math.floor(rand() * (hi - lo + 1))
