"""Titles (rules + API) and push notifications (subscriptions, the scheduler tick)."""

import pytest
from sqlalchemy import func, select

from app.config import Settings, get_settings
from app.game import levels, titles
from app.main import app
from app.models import PushLog, PushSubscription
from app.push import get_pusher
from tests.conftest import make_token
from tests.test_api import (
    DAY,
    FIRST_DAY_END,
    HOUR,
    START,
    add_daily,
    add_special,
    admin,
    clock,
    domain_id,
    make,
    me,
    new_day,
    rand,
    set_domain_level,
)

# ---------------------------------------------------------------------------------------------- the rules


def day(*done: bool) -> dict:
    return {
        "date": "2026-01-01",
        "quests": [{"name": "q", "rank": "E", "domainId": "d", "done": x, "xp": 15} for x in done],
    }


PERFECT, FAILED, PARTIAL, EMPTY = day(True, True), day(False, False), day(True, False), day()


def state(**over) -> dict:
    base = {
        "onboarded": True,
        "days": [],
        "domains": [{"id": "d1", "name": "Health", "weight": 5, "level": 1, "xp": 0}],
        "specialQuests": [],
        "rankHistory": [],
        "titles": [],
        "equippedTitle": None,
    }
    g = {**base, **over}
    # the main level has its own XP; these tests set it from the domains unless they give one
    return {"main": levels.main_from_domains(g["domains"]), **g}


def test_streak_titles_use_the_longest_run_and_skip_empty_days():
    assert titles.earned_keys(state(days=[PARTIAL, FAILED])) == []
    assert titles.earned_keys(state(days=[PERFECT])) == ["awakened"]
    week = [PERFECT, EMPTY, *[PERFECT] * 6]  # an empty day neither counts nor breaks the run
    assert titles.earned_keys(state(days=week)) == ["awakened", "unbroken"]
    broken = [*[PERFECT] * 6, PARTIAL, *[PERFECT] * 6]
    assert "unbroken" not in titles.earned_keys(state(days=broken))
    year = titles.earned_keys(state(days=[PERFECT] * 365))
    assert year == ["awakened", "unbroken", "iron_will", "relentless", "eternal_flame"]


def test_phoenix_needs_seven_perfect_days_straight_after_a_failed_day():
    assert "phoenix" in titles.earned_keys(state(days=[FAILED, *[PERFECT] * 7]))
    assert "phoenix" not in titles.earned_keys(state(days=[FAILED, *[PERFECT] * 6]))
    assert "phoenix" not in titles.earned_keys(state(days=[PARTIAL, *[PERFECT] * 7]))
    # empty days in between do not matter
    assert "phoenix" in titles.earned_keys(state(days=[FAILED, EMPTY, *[PERFECT] * 7]))


def test_rank_titles_come_from_the_main_level_and_domain_titles_from_the_domain():
    d = lambda lvl: [{"id": "d1", "name": "Health", "weight": 5, "level": lvl, "xp": 0}]
    assert titles.earned_keys(state(domains=d(5))) == []
    assert titles.earned_keys(state(domains=d(6))) == ["rank:D"]
    assert titles.earned_keys(state(domains=d(31))) == ["rank:D", "rank:C", "rank:B"]
    keys = titles.earned_keys(state(domains=d(100)))
    assert "rank:S" in keys and "apex" in keys and "adept:d1" in keys and "master:d1" in keys
    assert titles.earned_keys(state(domains=d(50)))[-1] == "adept:d1"


def test_special_quest_titles():
    def done(rank, days=7):
        return {"status": "completed", "rank": rank, "durationDays": days}

    assert titles.earned_keys(state(specialQuests=[{"status": "failed", "rank": "E", "durationDays": 7}])) == []
    assert titles.earned_keys(state(specialQuests=[done("C")])) == ["proven:C"]
    keys = titles.earned_keys(state(specialQuests=[done("E", 30), done("B")]))
    assert keys == ["proven:E", "proven:B", "long_haul"]
    assert "veteran" in titles.earned_keys(state(specialQuests=[done("E")] * 10))
    assert "warlord" in titles.earned_keys(state(specialQuests=[done("E")] * 50))


def test_risen_needs_the_lost_rank_to_be_won_back():
    down = {"kind": "down", "from": "D", "to": "E", "at": 1}
    up_d = {"kind": "up", "from": "E", "to": "D", "at": 2}
    up_e = {"kind": "up", "from": "D", "to": "C", "at": 3}
    assert "risen" not in titles.earned_keys(state(rankHistory=[down]))
    assert "risen" not in titles.earned_keys(state(rankHistory=[up_d, down]))
    assert "risen" in titles.earned_keys(state(rankHistory=[up_d, down, up_d]))
    assert "risen" not in titles.earned_keys(state(rankHistory=[down, up_e]))


def test_award_is_once_only_and_drops_titles_of_deleted_domains():
    g = state(days=[PERFECT], domains=[{"id": "d1", "name": "Health", "weight": 5, "level": 50, "xp": 0}])
    first = titles.award_titles(g, 1000)
    assert [e["key"] for e in first["events"]] == ["awakened", "rank:D", "rank:C", "rank:B", "adept:d1"]
    assert first["events"][-1]["name"] == "Adept of Health"
    again = titles.award_titles({**first["state"], "equippedTitle": "adept:d1"}, 2000)
    assert again["events"] == []
    gone = titles.award_titles(
        {
            **again["state"],
            "equippedTitle": "adept:d1",
            "domains": [{"id": "d2", "name": "Work", "weight": 5, "level": 1, "xp": 0}],
        },
        3000,
    )
    assert "adept:d1" not in [t["key"] for t in gone["state"]["titles"]]
    assert gone["state"]["equippedTitle"] is None


# ------------------------------------------------------------------------------------------------- the API


def finish_a_perfect_day(api, clock):
    add_daily(api)
    new_day(api, clock)
    for q in api.state()["dailyQuests"]:
        assert api.post(f"/dailies/{q['id']}/complete").status_code == 200
    clock.ms = FIRST_DAY_END + DAY + HOUR
    return api.get("/state").json()


def test_a_perfect_day_awards_awakened_once_and_it_can_be_equipped(me, clock):
    out = finish_a_perfect_day(me, clock)
    assert [e["key"] for e in out["events"] if e["type"] == "titleAcquired"] == ["awakened"]
    s = out["state"]
    assert [t["key"] for t in s["titles"]] == ["awakened"] and s["equippedTitle"] is None
    assert s["titles"][0]["name"] == "Awakened" and s["titles"][0]["earnedAt"] == clock.ms
    assert me.get("/state").json()["events"] == []  # not announced twice

    assert me.put("/title", {"key": "awakened"}).json()["state"]["equippedTitle"] == "awakened"
    assert me.state()["equippedTitle"] == "awakened"  # it stays saved
    assert me.put("/title", {"key": None}).json()["state"]["equippedTitle"] is None
    r = me.put("/title", {"key": "iron_will"})
    assert r.status_code == 409 and "not earned" in r.json()["detail"]


def test_a_domain_title_goes_with_its_domain(me, clock, db):
    fit = domain_id(me.state(), "Fitness")
    set_domain_level(db, me.uid, "Fitness", 50)
    s = me.get("/state").json()["state"]
    assert f"adept:{fit}" in [t["key"] for t in s["titles"]]
    assert next(t for t in s["titles"] if t["key"] == f"adept:{fit}")["name"] == "Adept of Fitness"
    assert me.put("/title", {"key": f"adept:{fit}"}).status_code == 200

    me.delete(f"/domains/{fit}")
    clock.ms = FIRST_DAY_END + HOUR  # the deletion lands at the day end
    s = me.get("/state").json()["state"]
    assert all(not t["key"].endswith(fit) for t in s["titles"]) and s["equippedTitle"] is None


def test_a_cleared_special_quest_awards_its_titles(me, clock, rand):
    q = add_special(me, rank="E", days=1)
    assert me.post(f"/specials/{q['id']}/accept").status_code == 200
    out = me.post(f"/specials/{q['id']}/complete").json()
    assert [e["key"] for e in out["events"] if e["type"] == "titleAcquired"] == ["proven:E"]


# --------------------------------------------------------------------------------------------- push / tick


class FakePusher:
    configured = True

    def __init__(self):
        self.sent: list[tuple[str, dict]] = []
        self.result = "ok"

    def send(self, endpoint, p256dh, auth, payload):
        self.sent.append((endpoint, payload))
        return self.result


@pytest.fixture
def pusher():
    p = FakePusher()
    app.dependency_overrides[get_pusher] = lambda: p
    yield p
    app.dependency_overrides.pop(get_pusher, None)


@pytest.fixture
def secret():
    s = Settings(
        tick_secret="tick-secret",
        vapid_public_key="PUB",
        vapid_private_key="PRIV",
        supabase_url="https://test-project.supabase.co",
    )
    app.dependency_overrides[get_settings] = lambda: s
    yield s
    app.dependency_overrides.pop(get_settings, None)


SUB = {"endpoint": "https://push.example/abc", "keys": {"p256dh": "pk", "auth": "ak"}}


def tick(client, secret_value="tick-secret"):
    return client.post("/internal/tick", headers={"X-Tick-Secret": secret_value} if secret_value else {})


def test_the_tick_is_protected_by_its_secret(client, secret, pusher):
    assert tick(client, None).status_code == 401
    assert tick(client, "nope").status_code == 401
    assert tick(client).status_code == 200


def test_the_tick_is_off_without_a_configured_secret(client, pusher):
    app.dependency_overrides[get_settings] = lambda: Settings(tick_secret="", _env_file=None)
    try:
        assert tick(client, "anything").status_code == 503
    finally:
        app.dependency_overrides.pop(get_settings, None)


def test_subscribe_and_unsubscribe(me, db, secret):
    assert me.get("/push/key").json() == {"key": "PUB"}
    assert me.post("/push/subscribe", SUB).status_code == 201
    assert me.post("/push/subscribe", SUB).status_code == 201  # twice is fine
    assert db.scalar(select(func.count()).select_from(PushSubscription)) == 1
    assert me.delete("/push/subscribe", {"endpoint": SUB["endpoint"]}).status_code == 200
    assert db.scalar(select(func.count()).select_from(PushSubscription)) == 0


def test_the_tick_ends_days_without_the_app_open(me, client, clock, secret, pusher):
    add_daily(me)
    new_day(me, clock)
    clock.ms = FIRST_DAY_END + 2 * DAY + HOUR  # two more days pass with nobody around
    assert tick(client).json()["daysChecked"] == 1
    clock.ms += 0  # a later look finds the days already ended, with their reports queued
    s = me.get("/state").json()
    assert len(s["state"]["pendingReports"]) == 2 and s["state"]["dayEndsAt"] > clock.ms


def test_reminders_and_warnings_go_out_once_a_day(me, client, clock, secret, pusher, db):
    add_daily(me)
    new_day(me, clock)
    me.post("/push/subscribe", SUB)
    end = me.state()["dayEndsAt"]
    clock.ms = end - 3 * HOUR
    assert tick(client).json()["pushesSent"] == 0  # more than 2 hours left
    clock.ms = end - 90 * 60 * 1000
    assert tick(client).json()["pushesSent"] >= 2  # the reminder and a warning
    kinds = {p["tag"] for _, p in pusher.sent}
    assert "levelup-reminder" in kinds and kinds & {"levelup-amber", "levelup-red"}
    n = len(pusher.sent)
    clock.ms = end - 30 * 60 * 1000
    assert tick(client).json()["pushesSent"] == 0 and len(pusher.sent) == n  # once per day each
    assert db.scalar(select(func.count()).select_from(PushLog)) == n


def test_switched_off_preferences_send_nothing(me, client, clock, secret, pusher):
    add_daily(me)
    new_day(me, clock)
    me.put("/settings", {"questReminders": False, "warnings": False})
    me.post("/push/subscribe", SUB)
    clock.ms = me.state()["dayEndsAt"] - HOUR
    assert tick(client).json()["pushesSent"] == 0 and pusher.sent == []


def test_a_dead_subscription_is_removed_and_the_push_retried_later(me, client, clock, secret, pusher, db):
    add_daily(me)
    new_day(me, clock)
    me.post("/push/subscribe", SUB)
    clock.ms = me.state()["dayEndsAt"] - HOUR
    pusher.result = "gone"
    assert tick(client).json()["pushesSent"] == 0
    assert db.scalar(select(func.count()).select_from(PushSubscription)) == 0
    assert db.scalar(select(func.count()).select_from(PushLog)) == 0  # nothing was delivered, so it may retry


def test_a_failed_send_is_not_marked_as_sent(me, client, clock, secret, pusher, db):
    add_daily(me)
    new_day(me, clock)
    me.post("/push/subscribe", SUB)
    clock.ms = me.state()["dayEndsAt"] - HOUR
    pusher.result = "error"
    assert tick(client).json()["pushesSent"] == 0
    pusher.result = "ok"
    assert tick(client).json()["pushesSent"] >= 1


def test_the_supabase_admin_call_sends_new_style_keys_in_apikey_only():
    from app.service import AuthAdmin

    def headers(key):
        return AuthAdmin(Settings(supabase_url="https://x.supabase.co", supabase_service_key=key))._headers()

    assert headers("sb_secret_abc") == {"apikey": "sb_secret_abc"}
    assert headers("eyJlegacy") == {"apikey": "eyJlegacy", "Authorization": "Bearer eyJlegacy"}
