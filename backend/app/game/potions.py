"""The potion market and inventory. Port of src/lib/game/potions.ts."""

from collections.abc import Callable

from app.game.rules import POTION_CATEGORIES, POTION_PRICE_BAND, RANK_ORDER

MIN_POTION_NAME = 2
MAX_POTION_NAME = 30
MAX_POTION_RULE = 60


def valid_price(n: float, rank: str) -> bool:
    """Whole-number price inside the rank's band (E 20-60 ... S 2,000-5,000)."""
    lo, hi = POTION_PRICE_BAND[rank]
    return isinstance(n, int | float) and not isinstance(n, bool) and n == int(n) and lo <= n <= hi


def _check(data: dict) -> str | None:
    if len(data["name"].strip()) < MIN_POTION_NAME:
        return "Name is too short"
    if data["rank"] not in RANK_ORDER:
        return "Choose a rank"
    if not valid_price(data["price"], data["rank"]):
        return "Cost is outside the band for this rank"
    if data["category"] not in POTION_CATEGORIES:
        return "Choose a category"
    if len(data["rule"].strip()) < 2:
        return "Add a usage rule"
    return None


def _next_id(ids: list[str]) -> str:
    n = len(ids) + 1
    while f"p{n}" in ids:
        n += 1
    return f"p{n}"


def create_potion(g: dict, data: dict, new_id: Callable[[], str] | None = None) -> dict:
    """data: {name, rank, price, category, rule}. Creating a potion is free. Every rank is open (no rank gating)."""
    error = _check(data)
    if error:
        return {"state": g, "error": error}
    rule = data["rule"].strip()[:MAX_POTION_RULE]
    potion = {
        "id": new_id() if new_id else _next_id([p["id"] for p in g["potions"]]),
        "name": data["name"].strip()[:MAX_POTION_NAME],
        "rank": data["rank"],
        "category": data["category"],
        "effect": rule,
        "rule": rule,
        "price": int(data["price"]),
    }
    return {"state": {**g, "potions": [*g["potions"], potion]}, "potion": potion}


def edit_potion(g: dict, pid: str, data: dict) -> dict:
    """Edit a listed potion. Copies already owned keep working (they are the same potion)."""
    old = next((p for p in g["potions"] if p["id"] == pid), None)
    if old is None:
        return {"state": g, "error": "Potion not found"}
    error = _check(data)
    if error:
        return {"state": g, "error": error}
    rule = data["rule"].strip()[:MAX_POTION_RULE]
    potion = {
        **old,
        "name": data["name"].strip()[:MAX_POTION_NAME],
        "rank": data["rank"],
        "category": data["category"],
        "effect": rule,
        "rule": rule,
        "price": int(data["price"]),
    }
    return {"state": {**g, "potions": [potion if p["id"] == pid else p for p in g["potions"]]}, "potion": potion}


def delete_potion(g: dict, pid: str) -> dict:
    """Remove a listing. Copies the player already owns stay in the Inventory."""
    p = next((x for x in g["potions"] if x["id"] == pid), None)
    if p is None:
        return g
    keep = g["inventory"].get(pid, 0) > 0 and not any(x["id"] == pid for x in g["retired"])
    return {
        **g,
        "potions": [x for x in g["potions"] if x["id"] != pid],
        "retired": [*g["retired"], p] if keep else g["retired"],
    }


def find_potion(g: dict, pid: str) -> dict | None:
    """A potion by id, whether it is still listed or was removed from the market after buying."""
    return next((p for p in g["potions"] if p["id"] == pid), None) or next(
        (p for p in g["retired"] if p["id"] == pid), None
    )


def can_afford(g: dict, p: dict) -> bool:
    return g["drachmae"] >= p["price"]


def buy_potion(g: dict, pid: str) -> dict:
    """Buy one potion: Drachmae down, Inventory up by one. The listing stays so it can be bought again."""
    p = next((x for x in g["potions"] if x["id"] == pid), None)
    if p is None or not can_afford(g, p):
        return {"state": g, "events": []}
    state = {
        **g,
        "drachmae": g["drachmae"] - p["price"],
        "inventory": {**g["inventory"], pid: g["inventory"].get(pid, 0) + 1},
    }
    event = {
        "type": "purchase",
        "name": p["name"],
        "rank": p["rank"],
        "category": p["category"],
        "rule": p["rule"],
        "cost": p["price"],
        "balFrom": g["drachmae"],
        "balTo": g["drachmae"] - p["price"],
    }
    return {"state": state, "events": [event]}


def consume_potion(g: dict, pid: str) -> dict:
    """Use one potion: it is consumed at once."""
    potion = find_potion(g, pid)
    if potion is None:
        return {"state": g, "events": []}
    q = g["inventory"].get(potion["id"], 0)
    if q < 1:
        return {"state": g, "events": []}
    event = {
        "type": "potionUse",
        "name": potion["name"],
        "rank": potion["rank"],
        "category": potion["category"],
        "rule": potion["rule"],
        "qFrom": q,
        "qTo": q - 1,
    }
    return {"state": {**g, "inventory": {**g["inventory"], potion["id"]: q - 1}}, "events": [event]}
