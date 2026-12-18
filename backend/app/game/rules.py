"""Game numbers. Agreed 2026-12-17, see backend-logic.md. The browser copy is src/lib/game/rules.ts:
change both together (the parity tests fail if they differ)."""

RANK_ORDER = ("E", "D", "C", "B", "A", "S")

# title, first level, last level
RANKS = {
    "E": ("Peasant", 1, 5),
    "D": ("Warrior", 6, 15),
    "C": ("Knight", 16, 30),
    "B": ("King", 31, 50),
    "A": ("Monarch", 51, 75),
    "S": ("Shadow Monarch", 76, 100),
}

MAX_LEVEL = 100
MIN_LEVEL = 1

# XP a domain needs to go from level L to L + 1, for L = 1..99:
#   round(100 x 1.06^L x min(1, 0.3 + 0.07 L)).
# A fixed table (built with exact decimal arithmetic), so Python and TypeScript can never round differently.
LEVEL_XP = (
    39,
    49,
    61,
    73,
    87,
    102,
    119,
    137,
    157,
    179,
    190,
    201,
    213,
    226,
    240,
    254,
    269,
    285,
    303,
    321,
    340,
    360,
    382,
    405,
    429,
    455,
    482,
    511,
    542,
    574,
    609,
    645,
    684,
    725,
    769,
    815,
    864,
    915,
    970,
    1029,
    1090,
    1156,
    1225,
    1299,
    1376,
    1459,
    1547,
    1639,
    1738,
    1842,
    1953,
    2070,
    2194,
    2326,
    2465,
    2613,
    2770,
    2936,
    3112,
    3299,
    3497,
    3706,
    3929,
    4165,
    4414,
    4679,
    4960,
    5258,
    5573,
    5908,
    6262,
    6638,
    7036,
    7458,
    7906,
    8380,
    8883,
    9416,
    9981,
    10580,
    11214,
    11887,
    12600,
    13357,
    14158,
    15007,
    15908,
    16862,
    17874,
    18946,
    20083,
    21288,
    22566,
    23919,
    25355,
    26876,
    28488,
    30198,
    32010,
)

WEIGHT_MIN = 1
WEIGHT_MAX = 10

# Daily quest XP gained on completion / lost on failure (same amount). Ranks above C are not used for dailies.
DAILY_XP = {"E": 15, "D": 30, "C": 50}
DAILY_DRACHMAE = {"E": 6, "D": 9, "C": 12}
DAILY_RANKS = ("C", "D", "E")

# Special quest base XP (a 1-day quest). Gained on completion, lost on failure. See DURATION_BONUS.
SPECIAL_XP = {"E": 100, "D": 250, "C": 500, "B": 1200, "A": 3000, "S": 7000}

# Longer contracts pay a little more, as a percentage (whole numbers, so rounding is exact everywhere).
DURATION_BONUS = {1: 100, 3: 105, 7: 110, 14: 120, 30: 130}
SPECIAL_DURATIONS = (1, 3, 7, 14, 30)

# Chest Drachmae range per special-quest rank for a 1-day quest (uniform roll, inclusive). Scaled by DURATION_BONUS.
CHEST_RANGE = {
    "E": (15, 35),
    "D": (30, 70),
    "C": (60, 120),
    "B": (100, 200),
    "A": (150, 300),
    "S": (250, 500),
}

# Price band a potion's cost must fall inside, per rank (Drachmae, inclusive).
POTION_PRICE_BAND = {
    "E": (20, 60),
    "D": (60, 150),
    "C": (150, 350),
    "B": (350, 800),
    "A": (800, 2000),
    "S": (2000, 5000),
}
POTION_CATEGORIES = ("Food", "Rest", "Leisure", "Social", "Shopping", "Special")

AMBER_WINDOW_MS = 2 * 60 * 60 * 1000  # risk is amber when fewer than this many ms remain and XP is at stake
DAY_END_LOCK_MS = 60 * 60 * 1000  # the day-end setting is locked this long before the day ends
DAY_MS = 24 * 60 * 60 * 1000


def xp_to_next_level(level: int) -> int:
    return LEVEL_XP[min(max(level, MIN_LEVEL), MAX_LEVEL - 1) - 1]


def scale_percent(value: int, percent: int) -> int:
    """value x percent / 100, rounded half up, in integers."""
    return (value * percent + 50) // 100


def special_xp_for(rank: str, days: int) -> int:
    """Special quest XP (reward and penalty) for a rank and duration."""
    return scale_percent(SPECIAL_XP[rank], DURATION_BONUS.get(days, 100))


def chest_range_for(rank: str, days: int) -> tuple[int, int]:
    lo, hi = CHEST_RANGE[rank]
    p = DURATION_BONUS.get(days, 100)
    return scale_percent(lo, p), scale_percent(hi, p)
