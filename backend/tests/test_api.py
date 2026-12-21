"""The API against a real Postgres: persistence, catch-up, errors, isolation between players, deletion."""

import base64
import io
import re
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime

import pytest
from PIL import Image
from sqlalchemy import select, text, update

from app.game.rules import POTION_CATEGORIES, chest_range_for, special_xp_for
from app.main import app
from app.models import ALL_TABLES, Domain, Player
from app.service import AuthAdmin, AuthAdminError, get_auth_admin, get_clock, get_rand
from tests.conftest import make_token

HOUR = 3_600_000
DAY = 24 * HOUR
# 2026-12-18 10:00 UTC. A new player's first day then ends at midnight 2026-12-19 00:00 UTC.
START = int(datetime(2026, 12, 18, 10, 0, tzinfo=UTC).timestamp() * 1000)
FIRST_DAY_END = START + 14 * HOUR

PROFILE = {
    "nickname": "Shadow",
    "realName": "Sung Jin",
    "dateOfBirth": "1995-04-12",
    "gender": "Male",
    "weightKg": 70.5,
    "heightCm": 178,
}


def onboarding_body(**over) -> dict:
    return {
        **PROFILE,
        "avatarId": "2",
        "domains": [{"name": "Fitness", "weight": 8}, {"name": "Studies", "weight": 5}],
        **over,
    }


class Clock:
    def __init__(self, ms: int):
        self.ms = ms

    def __call__(self) -> int:
        return self.ms

    def advance(self, ms: int) -> None:
        self.ms += ms


class Rand:
    value = 0.0

    def __call__(self) -> float:
        return self.value


class FakeAdmin:
    configured = True

    def __init__(self):
        self.deleted: list[uuid.UUID] = []
        self.fail = False

    def delete_user(self, user_id):
        if self.fail:
            raise AuthAdminError("down")
        self.deleted.append(user_id)


class Api:
    """One signed-in player talking to the API."""

    def __init__(self, client, uid: uuid.UUID, tz: str = "UTC"):
        self.client, self.uid = client, uid
        self.headers = {"Authorization": f"Bearer {make_token(uid)}", "X-Timezone": tz}

    def call(self, method: str, path: str, json=None):
        return self.client.request(method, path, json=json, headers=self.headers)

    def get(self, path):
        return self.call("GET", path)

    def post(self, path, json=None):
        return self.call("POST", path, json)

    def patch(self, path, json=None):
        return self.call("PATCH", path, json)

    def put(self, path, json=None):
        return self.call("PUT", path, json)

    def delete(self, path, json=None):
        return self.call("DELETE", path, json)

    def state(self) -> dict:
        r = self.get("/state")
        assert r.status_code == 200, r.text
        return r.json()["state"]

    def onboard(self, **over) -> dict:
        r = self.post("/onboarding", onboarding_body(**over))
        assert r.status_code == 201, r.text
        return r.json()["state"]


@pytest.fixture
def clock():
    c = Clock(START)
    app.dependency_overrides[get_clock] = lambda: c
    yield c
    app.dependency_overrides.pop(get_clock, None)


@pytest.fixture
def rand():
    r = Rand()
    app.dependency_overrides[get_rand] = lambda: r
    yield r
    app.dependency_overrides.pop(get_rand, None)


@pytest.fixture
def admin():
    a = FakeAdmin()
    app.dependency_overrides[get_auth_admin] = lambda: a
    yield a
    app.dependency_overrides.pop(get_auth_admin, None)


@pytest.fixture
def make(client, clock, rand):
    def _make(tz: str = "UTC") -> Api:
        return Api(client, uuid.uuid4(), tz)

    return _make


@pytest.fixture
def me(make) -> Api:
    """A player who has finished onboarding (Fitness w8, Studies w5)."""
    api = make()
    api.onboard()
    return api


def domain_id(state: dict, name: str) -> str:
    return next(d["id"] for d in state["domains"] if d["name"] == name)


def add_daily(api: Api, name="Run", rank="E", domain="Fitness") -> dict:
    r = api.post("/dailies", {"name": name, "domainId": domain_id(api.state(), domain), "rank": rank})
    assert r.status_code == 201, r.text
    return r.json()["created"]


def add_special(api: Api, name="Marathon", rank="E", days=7, domain="Fitness") -> dict:
    body = {"name": name, "domainId": domain_id(api.state(), domain), "rank": rank, "days": days}
    r = api.post("/specials", body)
    assert r.status_code == 201, r.text
    return r.json()["created"]


def set_domain_level(db, uid, name: str, level: int, xp: int = 0) -> None:
    db.execute(update(Domain).where(Domain.player_id == uid, Domain.name == name).values(level=level, xp=xp))
    db.commit()


def set_main_level(db, uid, level: int, xp: int = 0) -> None:
    db.execute(update(Player).where(Player.id == uid).values(main_level=level, main_xp=xp))
    db.commit()


def new_day(api: Api, clock: Clock) -> dict:
    """Move past the first day end so quests created today count."""
    clock.ms = FIRST_DAY_END + HOUR
    return api.state()


# ----------------------------------------------------------------------------------------------- access


def test_every_route_needs_sign_in(client):
    checked = 0
    for path, methods in app.openapi()["paths"].items():
        if path in ("/health", "/internal/tick"):  # the tick has its own secret (see test_titles_push.py)
            continue
        url = re.sub(r"\{[^}]+\}", str(uuid.uuid4()), path)
        for method in methods:
            r = client.request(method.upper(), url)
            assert r.status_code == 401, f"{method.upper()} {path} answered {r.status_code}"
            checked += 1
    assert checked >= 25


def test_bad_body_is_one_readable_message(me):
    r = me.post("/dailies", {})
    assert r.status_code == 422
    assert isinstance(r.json()["detail"], str)
    assert "name" in r.json()["detail"]


def test_unknown_and_foreign_ids_are_404(make, me):
    other = make()
    other.onboard()
    q = add_daily(me)
    assert other.post(f"/dailies/{q['id']}/complete").status_code == 404
    assert me.post("/dailies/not-a-uuid/complete").status_code == 404
    assert me.post(f"/specials/{uuid.uuid4()}/accept").status_code == 404
    assert other.delete(f"/domains/{domain_id(me.state(), 'Fitness')}").status_code == 404


# ----------------------------------------------------------------------------------------------- onboarding


def test_new_player_is_blank_and_not_onboarded(make):
    s = make().state()
    assert s["onboarded"] is False
    assert s["domains"] == [] and s["pendingReports"] == []


def test_onboarding_creates_the_player(make, clock):
    api = make()
    s = api.onboard()
    assert s["onboarded"] is True
    assert s["player"]["nickname"] == "Shadow"
    assert s["player"]["weightKg"] == 70.5
    assert s["player"]["avatarId"] == "2"
    assert [d["name"] for d in s["domains"]] == ["Fitness", "Studies"]
    assert all(d["level"] == 1 and d["xp"] == 0 for d in s["domains"])
    assert [d["weight"] for d in s["domains"]] == [8, 5]
    uuid.UUID(s["domains"][0]["id"])
    assert s["dayEndsAt"] == FIRST_DAY_END
    assert s["dayStart"] == {"level": 1, "xp": 0, "need": 39}
    assert s["settings"]["dayEnd"] == "00:00"
    assert s["drachmae"] == 0


def test_state_survives_a_reload(me):
    r = me.post("/dailies", {"name": "Run", "domainId": domain_id(me.state(), "Fitness"), "rank": "E"})
    assert r.json()["state"] == me.state()


def test_guide_flag_starts_false_and_stays_true(me):
    assert me.state()["guideSeen"] is False
    for _ in range(2):  # calling it twice is harmless
        r = me.post("/guide/seen")
        assert r.status_code == 200 and r.json()["state"]["guideSeen"] is True
    assert me.state()["guideSeen"] is True


def test_onboarding_twice_is_a_conflict(me):
    assert me.post("/onboarding", onboarding_body()).status_code == 409


@pytest.mark.parametrize(
    "change",
    [
        {"gender": "Robot"},
        {"dateOfBirth": "not-a-date"},
        {"dateOfBirth": "2999-01-01"},
        {"dateOfBirth": "1850-01-01"},
        {"nickname": "   "},
        {"weightKg": 5},
        {"heightCm": 400},
        {"avatarId": "9"},
        {"avatarId": "up"},
        {"domains": []},
        {"domains": [{"name": "A", "weight": 5}, {"name": "a", "weight": 5}]},
        {"domains": [{"name": "  ", "weight": 5}]},
        {"domains": [{"name": "A", "weight": 11}]},
    ],
)
def test_onboarding_rejects_bad_input(make, change):
    api = make()
    assert api.post("/onboarding", onboarding_body(**change)).status_code == 422
    assert api.state()["onboarded"] is False


def test_onboarding_with_a_photo(make):
    api = make()
    s = api.onboard(avatarId="up", avatarImage=png_data_url())
    assert s["player"]["avatarId"] == "up"
    assert s["player"]["avatarUrl"].startswith("data:image/webp;base64,")


def test_timezone_header_sets_the_zone_and_bad_names_are_ignored(make, db):
    api = make(tz="Asia/Calcutta")
    api.onboard()
    assert db.get(Player, api.uid).timezone == "Asia/Calcutta"
    api.headers["X-Timezone"] = "Not/AZone"
    api.state()
    db.expire_all()
    assert db.get(Player, api.uid).timezone == "Asia/Calcutta"


# ----------------------------------------------------------------------------------------------- daily quests


def test_new_daily_starts_tomorrow(me):
    q = add_daily(me)
    assert q["startsTomorrow"] is True and q["done"] is False
    r = me.post(f"/dailies/{q['id']}/complete")
    assert r.status_code == 409


def test_daily_rank_must_be_open_in_the_domain(me):
    did = domain_id(me.state(), "Fitness")
    r = me.post("/dailies", {"name": "Run", "domainId": did, "rank": "C"})
    assert r.status_code == 422 and "locked" in r.json()["detail"]
    assert me.post("/dailies", {"name": "R", "domainId": did, "rank": "E"}).json()["detail"] == "Name is too short"
    assert me.post("/dailies", {"name": "Run", "domainId": str(uuid.uuid4()), "rank": "E"}).status_code == 422


def test_completing_a_daily_pays_xp_and_drachmae(me, clock):
    q = add_daily(me)
    new_day(me, clock)
    r = me.post(f"/dailies/{q['id']}/complete")
    assert r.status_code == 200, r.text
    s = r.json()["state"]
    fitness = next(d for d in s["domains"] if d["name"] == "Fitness")
    assert (fitness["level"], fitness["xp"]) == (1, 15)
    assert s["drachmae"] == 6
    assert next(x for x in s["dailyQuests"] if x["id"] == q["id"])["done"] is True
    assert s["xpLog"][-1] | {"at": 0} == {
        "at": 0,
        "domainId": fitness["id"],
        "source": "daily",
        "name": "Run",
        "amount": 15,
        "levelAfter": 1,
    }
    event = r.json()["events"][0]
    assert event["type"] == "questComplete" and event["xp"] == 15 and event["drachmae"] == 6
    assert s == me.state()
    assert me.post(f"/dailies/{q['id']}/complete").status_code == 409


def test_two_devices_cannot_both_complete_a_quest(me, clock):
    q = add_daily(me)
    new_day(me, clock)
    with ThreadPoolExecutor(2) as pool:
        codes = sorted(
            f.result().status_code for f in [pool.submit(me.post, f"/dailies/{q['id']}/complete") for _ in range(2)]
        )
    assert codes == [200, 409]
    assert me.state()["drachmae"] == 6


def test_missed_days_end_in_order_with_the_full_penalty(me, clock):
    for name in ("A one", "B two", "C three"):
        add_daily(me, name)
    new_day(me, clock)
    for q in me.state()["dailyQuests"]:
        assert me.post(f"/dailies/{q['id']}/complete").status_code == 200
    s = me.state()
    assert next(d for d in s["domains"] if d["name"] == "Fitness")["level"] == 2
    # the player is away: day 2 ends (perfect), then two more days end with nothing done
    clock.ms = FIRST_DAY_END + 3 * DAY + HOUR
    r = me.get("/state")
    s = r.json()["state"]
    assert [x["kind"] for x in s["pendingReports"]] == ["perfect", "failed", "failed"]
    ends = [x["endedAt"] for x in s["pendingReports"]]
    assert ends == [FIRST_DAY_END + DAY, FIRST_DAY_END + 2 * DAY, FIRST_DAY_END + 3 * DAY]
    fitness = next(d for d in s["domains"] if d["name"] == "Fitness")
    assert (fitness["level"], fitness["xp"]) == (1, 0)
    assert len(s["days"]) == 3 and s["dayEndsAt"] == FIRST_DAY_END + 4 * DAY
    assert [e["source"] for e in s["xpLog"]].count("penalty") == 6
    assert s["dayStart"] == {"level": 1, "xp": 0, "need": 39}
    # the perfect day lifted the main level to 2 and the two failed days took it back: one drop for the whole gap,
    # then the Awakened title for the first perfect day
    assert s["main"] == {"level": 1, "xp": 0}
    events = r.json()["events"]
    assert [e["type"] for e in events] == ["levelDown", "titleAcquired"]
    assert (events[0]["from"], events[0]["to"], events[1]["key"]) == (2, 1, "awakened")
    # asking again does not end the days twice
    again = me.get("/state").json()
    assert again["state"] == s and again["events"] == []


def test_a_long_absence_announces_the_level_drop_once(me, clock, db):
    set_domain_level(db, me.uid, "Fitness", 5)
    set_domain_level(db, me.uid, "Studies", 5)
    set_main_level(db, me.uid, 5)
    for name in ("A one", "B two", "C three"):
        add_daily(me, name)
    new_day(me, clock)
    clock.ms = FIRST_DAY_END + 3 * DAY + HOUR
    r = me.get("/state")
    s = r.json()["state"]
    assert len(s["pendingReports"]) == 3 and all(x["kind"] == "failed" for x in s["pendingReports"])
    fitness = next(d for d in s["domains"] if d["name"] == "Fitness")
    assert fitness["level"] < 5
    drops = [e for e in r.json()["events"] if e["type"] == "levelDown"]
    assert len(drops) == 1 and drops[0]["from"] == 5 and drops[0]["to"] < 5 and drops[0]["lost"] == 135
    assert me.get("/state").json()["events"] == []


def test_reports_are_closed_one_at_a_time(me, clock):
    add_daily(me)
    new_day(me, clock)
    clock.ms = FIRST_DAY_END + 3 * DAY + HOUR
    reports = me.state()["pendingReports"]
    assert len(reports) == 3
    # naming the report makes a double tap harmless
    for _ in range(2):
        s = me.post("/reports/ack", {"endedAt": reports[0]["endedAt"]}).json()["state"]
    assert [x["endedAt"] for x in s["pendingReports"]] == [x["endedAt"] for x in reports[1:]]
    s = me.post("/reports/ack").json()["state"]
    assert len(s["pendingReports"]) == 1
    assert me.post("/reports/ack").json()["state"]["pendingReports"] == []


def test_failed_action_saves_nothing_not_even_the_catch_up(me, clock, db):
    q = add_daily(me)
    clock.ms = FIRST_DAY_END + 2 * HOUR
    stale = db.get(Player, me.uid).day_ends_at
    assert me.post(f"/dailies/{uuid.uuid4()}/complete").status_code == 404
    assert me.post("/dailies", {"name": "x", "domainId": q["domainId"], "rank": "E"}).status_code == 422
    db.expire_all()
    assert db.get(Player, me.uid).day_ends_at == stale
    assert me.state()["dayEndsAt"] == FIRST_DAY_END + DAY


# ----------------------------------------------------------------------------------------------- special quests


def test_special_eligibility_is_per_domain(me):
    did = domain_id(me.state(), "Fitness")
    body = {"name": "Big goal", "domainId": did, "days": 7}
    assert me.post("/specials", {**body, "rank": "D"}).status_code == 201  # one above E
    assert me.post("/specials", {**body, "rank": "C"}).status_code == 422
    assert me.post("/specials", {**body, "rank": "E", "days": 60}).status_code == 422
    assert me.post("/specials", {**body, "rank": "E", "note": "  why  "}).json()["created"]["note"] == "why"


def test_special_contract_flow_and_chest(me, clock, rand):
    q = add_special(me, days=7)
    assert q["status"] == "inactive" and q["deadlineAt"] == 0
    assert me.post(f"/specials/{q['id']}/complete").status_code == 409
    s = me.post(f"/specials/{q['id']}/accept").json()["state"]
    sq = s["specialQuests"][0]
    assert sq["status"] == "active" and sq["deadlineAt"] == START + 7 * DAY and sq["acceptedAt"] == START
    assert me.post(f"/specials/{q['id']}/accept").status_code == 409
    assert (
        me.patch(f"/specials/{q['id']}", {"name": "New", "domainId": q["domainId"], "rank": "E", "days": 7}).status_code
        == 409
    )

    clock.advance(2 * DAY)
    rand.value = 0.0
    r = me.post(f"/specials/{q['id']}/complete")
    assert r.status_code == 200, r.text
    lo, _hi = chest_range_for("E", 7)
    xp = special_xp_for("E", 7)
    s = r.json()["state"]
    sq = s["specialQuests"][0]
    assert sq["status"] == "completed" and sq["reward"] == lo and sq["endedAt"] == clock.ms
    assert s["drachmae"] == lo
    fitness = next(d for d in s["domains"] if d["name"] == "Fitness")
    assert fitness["level"] > 1 or fitness["xp"] > 0
    chest = r.json()["events"][0]
    assert chest["type"] == "chest" and chest["drachmae"] == lo and chest["xp"] == xp
    assert [e["source"] for e in s["xpLog"]] == ["special"]
    assert s == me.state()


def test_chest_roll_uses_the_whole_range(me, rand):
    q = add_special(me, days=1)
    me.post(f"/specials/{q['id']}/accept")
    rand.value = 0.999999
    me.post(f"/specials/{q['id']}/complete")
    assert me.state()["drachmae"] == chest_range_for("E", 1)[1]


def test_edit_saved_special_and_never_lower_the_rank(me):
    q = add_special(me, rank="D", days=3)
    body = {"name": "Renamed", "domainId": q["domainId"], "rank": "D", "days": 14}
    r = me.patch(f"/specials/{q['id']}", body)
    assert r.status_code == 200 and r.json()["created"]["durationDays"] == 14
    assert me.patch(f"/specials/{q['id']}", {**body, "rank": "E"}).status_code == 422


def test_abandoning_costs_the_xp_it_would_have_paid(me, db):
    set_domain_level(db, me.uid, "Fitness", 10, xp=50)
    q = add_special(me, days=3)
    me.post(f"/specials/{q['id']}/accept")
    r = me.post(f"/specials/{q['id']}/abandon")
    assert r.status_code == 200, r.text
    s = r.json()["state"]
    assert s["specialQuests"][0]["status"] == "abandoned"
    entry = s["xpLog"][-1]
    assert entry["source"] == "penalty" and entry["amount"] == -special_xp_for("E", 3)
    assert s["drachmae"] == 0
    assert me.post(f"/specials/{q['id']}/abandon").status_code == 409


def test_missing_the_deadline_is_a_penalty_once(me, clock, db):
    set_domain_level(db, me.uid, "Fitness", 10, xp=50)
    q = add_special(me, days=1)
    me.post(f"/specials/{q['id']}/accept")
    clock.ms = START + DAY + 2 * HOUR
    s = me.state()
    assert s["specialQuests"][0]["status"] == "overdue"
    penalties = [e for e in s["xpLog"] if e["source"] == "penalty"]
    assert len(penalties) == 1 and penalties[0]["amount"] == -special_xp_for("E", 1)
    clock.advance(HOUR)
    assert len([e for e in me.state()["xpLog"] if e["source"] == "penalty"]) == 1
    assert me.post(f"/specials/{q['id']}/complete").status_code == 409
    clock.advance(DAY)  # the next day end moves it into history
    assert me.state()["specialQuests"][0]["status"] == "failed"


# ----------------------------------------------------------------------------------------------- potions


def potion(**over) -> dict:
    return {
        "name": "Cheat meal",
        "rank": "E",
        "price": 40,
        "category": POTION_CATEGORIES[0],
        "rule": "Once a week",
        **over,
    }


def give_drachmae(db, uid, n: int) -> None:
    db.execute(update(Player).where(Player.id == uid).values(drachmae=n))
    db.commit()


def test_potion_price_must_be_inside_the_band(me):
    assert me.post("/potions", potion(price=19)).status_code == 422
    assert me.post("/potions", potion(price=61)).status_code == 422
    assert me.post("/potions", potion(rank="S", price=40)).status_code == 422
    assert me.post("/potions", potion(category="Nope")).status_code == 422
    r = me.post("/potions", potion(rank="S", price=2000))
    assert r.status_code == 201 and r.json()["created"]["price"] == 2000


def test_buy_and_use_a_potion(me, db):
    p = me.post("/potions", potion()).json()["created"]
    assert me.post(f"/potions/{p['id']}/buy").status_code == 409
    give_drachmae(db, me.uid, 100)
    r = me.post(f"/potions/{p['id']}/buy")
    assert r.status_code == 200, r.text
    s = r.json()["state"]
    assert s["drachmae"] == 60 and s["inventory"] == {p["id"]: 1}
    assert r.json()["events"][0]["type"] == "purchase"
    me.post(f"/potions/{p['id']}/buy")
    assert me.state()["inventory"] == {p["id"]: 2}
    u = me.post(f"/potions/{p['id']}/use")
    assert u.json()["state"]["inventory"] == {p["id"]: 1}
    assert u.json()["events"][0]["type"] == "potionUse"
    me.post(f"/potions/{p['id']}/use")
    assert me.post(f"/potions/{p['id']}/use").status_code == 409
    assert me.state()["inventory"] == {p["id"]: 0}


def test_edit_and_delete_a_listing_keeps_owned_copies(me, db):
    p = me.post("/potions", potion()).json()["created"]
    r = me.patch(f"/potions/{p['id']}", potion(name="Dessert", price=50))
    assert r.status_code == 200 and r.json()["created"]["name"] == "Dessert"
    assert me.patch(f"/potions/{p['id']}", potion(price=500)).status_code == 422
    give_drachmae(db, me.uid, 100)
    me.post(f"/potions/{p['id']}/buy")
    s = me.delete(f"/potions/{p['id']}").json()["state"]
    assert s["potions"] == [] and [x["id"] for x in s["retired"]] == [p["id"]]
    assert s == me.state()
    assert me.post(f"/potions/{p['id']}/use").status_code == 200  # retired potions stay usable
    assert me.post(f"/potions/{p['id']}/buy").status_code == 404  # but can not be bought again
    # a listing nobody owns just disappears
    q = me.post("/potions", potion(name="Spare")).json()["created"]
    s = me.delete(f"/potions/{q['id']}").json()["state"]
    assert s["retired"] and all(x["id"] != q["id"] for x in s["retired"] + s["potions"])
    assert me.delete(f"/potions/{q['id']}").status_code == 404


# ----------------------------------------------------------------------------------------------- profile


def png_data_url(size=(300, 200), fmt="PNG") -> str:
    buf = io.BytesIO()
    Image.new("RGB", size, (200, 30, 60)).save(buf, format=fmt)
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(buf.getvalue()).decode()


def test_edit_profile(me):
    r = me.patch("/profile", {**PROFILE, "nickname": "Hunter", "weightKg": 65, "avatarId": "5"})
    assert r.status_code == 200, r.text
    p = r.json()["state"]["player"]
    assert (p["nickname"], p["weightKg"], p["avatarId"]) == ("Hunter", 65.0, "5")
    # leaving the avatar out keeps it
    assert me.patch("/profile", PROFILE).json()["state"]["player"]["avatarId"] == "5"
    assert me.patch("/profile", {**PROFILE, "nickname": ""}).status_code == 422
    assert me.patch("/profile", {**PROFILE, "avatarId": "up"}).status_code == 422


def test_avatar_upload_is_resized_and_replaceable(me):
    r = me.post("/avatar", {"image": png_data_url()})
    assert r.status_code == 200, r.text
    p = r.json()["state"]["player"]
    assert p["avatarId"] == "up"
    raw = base64.b64decode(p["avatarUrl"].split(",", 1)[1])
    img = Image.open(io.BytesIO(raw))
    assert img.format == "WEBP" and img.size == (256, 256)
    # keeping "up" in an edit keeps the photo; choosing a preset drops it
    assert "avatarUrl" in me.patch("/profile", {**PROFILE, "avatarId": "up"}).json()["state"]["player"]
    p = me.patch("/profile", {**PROFILE, "avatarId": "3"}).json()["state"]["player"]
    assert p["avatarId"] == "3" and "avatarUrl" not in p


def test_avatar_limits(me):
    assert me.post("/avatar", {"image": "data:image/png;base64," + "A" * 7_500_000}).status_code == 413
    big = base64.b64encode(b"\x00" * (5 * 1024 * 1024 + 1)).decode()
    assert me.post("/avatar", {"image": "data:image/png;base64," + big}).status_code == 413
    assert me.post("/avatar", {"image": "hello"}).status_code == 422
    assert me.post("/avatar", {"image": "data:image/png;base64,!!!"}).status_code == 422
    not_an_image = base64.b64encode(b"just some text").decode()
    assert me.post("/avatar", {"image": "data:image/png;base64," + not_an_image}).status_code == 422
    assert me.state()["player"]["avatarId"] == "2"


def test_settings_and_day_end(me, clock):
    s = me.put("/settings", {"questReminders": False, "warnings": False}).json()["state"]
    assert s["settings"]["questReminders"] is False and s["settings"]["warnings"] is False
    s = me.put("/settings/day-end", {"dayEnd": "22:00"}).json()["state"]
    assert s["settings"]["dayEnd"] == "00:00" and s["settings"]["nextDayEnd"] == "22:00"
    assert me.put("/settings/day-end", {"dayEnd": "00:00"}).json()["state"]["settings"].get("nextDayEnd") is None
    assert me.put("/settings/day-end", {"dayEnd": "12:34"}).status_code == 422
    clock.ms = FIRST_DAY_END - 30 * 60 * 1000
    assert me.put("/settings/day-end", {"dayEnd": "22:00"}).status_code == 409


def test_a_new_day_end_time_starts_with_the_next_day(me, clock):
    me.put("/settings/day-end", {"dayEnd": "22:00"})
    clock.ms = FIRST_DAY_END + HOUR
    s = me.state()
    assert s["settings"]["dayEnd"] == "22:00" and "nextDayEnd" not in s["settings"]
    assert s["dayEndsAt"] == FIRST_DAY_END + 22 * HOUR


# ----------------------------------------------------------------------------------------------- domains


def test_adding_a_domain_does_not_move_the_main_level(me, db):
    set_domain_level(db, me.uid, "Fitness", 20)
    set_domain_level(db, me.uid, "Studies", 20)
    set_main_level(db, me.uid, 20)
    r = me.post("/domains", {"name": "Career"})
    assert r.status_code == 201, r.text
    s = r.json()["state"]
    assert next(d for d in s["domains"] if d["name"] == "Career") | {"id": ""} == {
        "id": "",
        "name": "Career",
        "weight": 5,
        "level": 1,
        "xp": 0,
    }
    # the main level has its own XP: a new level-1 domain does not pull it down (only the rank titles for the
    # level the test set are awarded)
    assert {e["type"] for e in r.json()["events"]} == {"titleAcquired"}
    assert s["main"] == {"level": 20, "xp": 0} and s["rankHistory"] == []
    assert me.post("/domains", {"name": " career "}).status_code == 422


def test_weight_change_waits_for_the_day_end(me, clock):
    did = domain_id(me.state(), "Fitness")
    s = me.patch(f"/domains/{did}", {"weight": 2}).json()["state"]
    assert s["domains"][0]["weight"] == 8
    assert s["pendingDomainChanges"] == [{"domainId": did, "kind": "weight", "weight": 2}]
    # the same weight again cancels it
    assert me.patch(f"/domains/{did}", {"weight": 8}).json()["state"]["pendingDomainChanges"] == []
    me.patch(f"/domains/{did}", {"weight": 2})
    assert me.delete(f"/domains/{did}/schedule").json()["state"]["pendingDomainChanges"] == []
    me.patch(f"/domains/{did}", {"weight": 2})
    assert me.patch(f"/domains/{did}", {"weight": 11}).status_code == 422
    clock.ms = FIRST_DAY_END + HOUR
    s = me.state()
    assert s["domains"][0]["weight"] == 2 and s["pendingDomainChanges"] == []


def test_deleting_a_domain_is_scheduled_then_wipes_everything_of_it(me, clock, db):
    fitness, studies = domain_id(me.state(), "Fitness"), domain_id(me.state(), "Studies")
    add_daily(me, "Run", domain="Fitness")
    add_daily(me, "Read", domain="Studies")
    q = add_special(me, "Marathon", domain="Fitness")
    new_day(me, clock)
    for d in me.state()["dailyQuests"]:
        me.post(f"/dailies/{d['id']}/complete")
    clock.advance(DAY)  # day 2 ends: one record with both quests
    assert len(me.state()["days"][-1]["quests"]) == 2
    me.post(f"/specials/{q['id']}/accept")

    r = me.delete(f"/domains/{fitness}")
    assert r.status_code == 200, r.text
    s = r.json()["state"]
    assert [d["name"] for d in s["domains"]] == ["Fitness", "Studies"]
    assert s["pendingDomainChanges"] == [{"domainId": fitness, "kind": "delete"}]
    assert me.patch(f"/domains/{fitness}", {"weight": 3}).status_code == 409
    me.delete(f"/domains/{fitness}/schedule")
    assert me.state()["pendingDomainChanges"] == []
    me.delete(f"/domains/{fitness}")
    assert me.delete(f"/domains/{studies}").status_code == 422  # one domain must stay

    clock.advance(DAY)
    s = me.state()
    assert [d["name"] for d in s["domains"]] == ["Studies"]
    assert [d["name"] for d in s["dailyQuests"]] == ["Read"]
    assert s["specialQuests"] == []
    assert all(e["domainId"] == studies for e in s["xpLog"])
    assert all(q["domainId"] == studies for r in s["days"] for q in r["quests"]) and s["days"]
    assert s["pendingDomainChanges"] == []
    for table in ("domains", "daily_quests", "special_quests", "xp_log", "day_record_quests"):
        n = (
            db.execute(text(f"SELECT count(*) FROM {table} WHERE domain_id = :d"), {"d": fitness}).scalar_one()
            if table != "domains"
            else 0
        )
        assert n == 0
    assert (
        db.execute(
            text(
                "SELECT count(*) FROM day_records r WHERE NOT EXISTS (SELECT 1 FROM day_record_quests q WHERE q.day_record_id = r.id)"
            )
        ).scalar_one()
        == 0
    )


# ----------------------------------------------------------------------------------------------- export and deletion


def test_export_has_everything_and_records_the_backup(me, clock):
    add_daily(me)
    r = me.get("/export")
    assert r.status_code == 200
    assert (
        "attachment" in r.headers["content-disposition"]
        and "levelup-backup-2026-12-18" in r.headers["content-disposition"]
    )
    body = r.json()
    assert body["app"] == "LevelUp" and body["player"]["nickname"] == "Shadow"
    assert len(body["domains"]) == 2 and len(body["dailyQuests"]) == 1
    assert set(body["history"]) == {"days", "xpLog", "rankHistory"}
    assert body["settings"]["lastBackupAt"] == START
    assert me.state()["settings"]["lastBackupAt"] == START


def count_rows(db) -> dict[str, int]:
    return {t: db.execute(text(f'SELECT count(*) FROM "{t}"')).scalar_one() for t in ALL_TABLES}


def test_delete_account_removes_everything_of_the_player(make, admin, db, clock):
    api, other = make(), make()
    api.onboard(avatarId="up", avatarImage=png_data_url())
    other.onboard()
    add_daily(api)
    add_special(api)
    api.post("/potions", potion())
    other_before = db.execute(select(Domain).where(Domain.player_id == other.uid)).scalars().all()
    clock.ms = FIRST_DAY_END + 2 * DAY
    api.state()  # history rows exist

    assert api.delete("/account", {"confirm": "nope"}).status_code == 422
    assert db.get(Player, api.uid) is not None
    r = api.delete("/account", {"confirm": "DELETE"})
    assert r.status_code == 200 and r.json() == {"deleted": True}
    assert admin.deleted == [api.uid]
    db.expire_all()
    assert db.get(Player, api.uid) is None
    counts = count_rows(db)
    # only the other player's rows are left
    assert counts["players"] == 1 and counts["domains"] == len(other_before)
    for table in (
        "daily_quests",
        "special_quests",
        "potions",
        "xp_log",
        "day_records",
        "day_record_quests",
        "pending_reports",
    ):
        assert counts[table] == 0, table
    # repeating is safe
    assert api.delete("/account", {"confirm": "DELETE"}).status_code == 200
    assert other.state()["onboarded"] is True


def test_delete_account_reports_a_sign_in_failure_and_can_be_retried(make, admin, db):
    api = make()
    api.onboard()
    admin.fail = True
    r = api.delete("/account", {"confirm": "DELETE"})
    assert r.status_code == 502 and "deleted" in r.json()["detail"]
    assert db.get(Player, api.uid) is None
    admin.fail = False
    assert api.delete("/account", {"confirm": "DELETE"}).status_code == 200
    assert admin.deleted == [api.uid]


def test_delete_account_needs_the_server_to_be_set_up(make, db):
    api = make()
    api.onboard()
    unconfigured = AuthAdmin(type("S", (), {"supabase_url": "", "supabase_service_key": ""})())
    app.dependency_overrides[get_auth_admin] = lambda: unconfigured
    try:
        assert api.delete("/account", {"confirm": "DELETE"}).status_code == 503
    finally:
        app.dependency_overrides.pop(get_auth_admin, None)
    assert db.get(Player, api.uid) is not None
