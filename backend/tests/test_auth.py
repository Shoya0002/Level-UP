import uuid

from app.config import Settings, get_settings
from app.main import app
from app.models import Player
from tests.conftest import OTHER_KEY, make_token


def bearer(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_state_needs_sign_in(client):
    r = client.get("/state")
    assert r.status_code == 401
    assert r.json()["detail"] == "Not signed in"


def test_state_new_user_is_not_onboarded(client):
    uid = uuid.uuid4()
    r = client.get("/state", headers=bearer(make_token(uid)))
    assert r.status_code == 200
    assert r.json()["state"]["onboarded"] is False
    assert r.json()["events"] == []


def test_state_onboarded_player(client, db):
    uid = uuid.uuid4()
    db.add(Player(id=uid, onboarded=True, nickname="Shadow"))
    db.commit()
    r = client.get("/state", headers=bearer(make_token(uid)))
    assert r.json()["state"]["onboarded"] is True
    assert r.json()["state"]["player"]["nickname"] == "Shadow"


def test_expired_token(client):
    r = client.get("/state", headers=bearer(make_token(expires_in=-60)))
    assert r.status_code == 401
    assert r.json()["detail"] == "Session expired"


def test_wrong_audience(client):
    r = client.get("/state", headers=bearer(make_token(aud="anon")))
    assert r.status_code == 401


def test_wrong_issuer(client):
    r = client.get("/state", headers=bearer(make_token(iss="https://evil.supabase.co/auth/v1")))
    assert r.status_code == 401


def test_signed_by_another_key(client):
    r = client.get("/state", headers=bearer(make_token(key=OTHER_KEY)))
    assert r.status_code == 401


def test_unknown_key_id(client):
    r = client.get("/state", headers=bearer(make_token(kid="rotated-away")))
    assert r.status_code == 401


def test_garbage_token(client):
    r = client.get("/state", headers=bearer("not.a.jwt"))
    assert r.status_code == 401


def test_hs256_rejected_without_secret(client):
    r = client.get("/state", headers=bearer(make_token(key="x" * 32, alg="HS256")))
    assert r.status_code == 401


def test_hs256_accepted_with_legacy_secret(client):
    secret = "legacy-project-jwt-secret-at-least-32-bytes"
    base = get_settings()
    app.dependency_overrides[get_settings] = lambda: Settings(
        database_url=base.database_url, supabase_url=base.supabase_url, supabase_jwt_secret=secret
    )
    try:
        r = client.get("/state", headers=bearer(make_token(key=secret, alg="HS256")))
        assert r.status_code == 200
    finally:
        app.dependency_overrides.clear()
