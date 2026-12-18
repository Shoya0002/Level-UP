"""Test setup: a separate Postgres database (levelup_test) and a locally generated signing key in place of
Supabase's, so tests need no Supabase project and never touch dev data."""

import os
import time
import uuid

# Must be set before the app (and its engine) is imported.
os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL", "postgresql+psycopg://levelup:levelup@localhost:54329/levelup_test"
)
os.environ["SUPABASE_URL"] = "https://test-project.supabase.co"
os.environ["SUPABASE_JWT_SECRET"] = ""

import jwt
import pytest
from alembic import command
from alembic.config import Config
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi.testclient import TestClient
from sqlalchemy import text

from app import auth
from app.config import get_settings
from app.db import SessionLocal, engine
from app.main import app

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ISSUER = "https://test-project.supabase.co/auth/v1"
SIGNING_KEY = ec.generate_private_key(ec.SECP256R1())
OTHER_KEY = ec.generate_private_key(ec.SECP256R1())


def alembic_config() -> Config:
    cfg = Config(os.path.join(BACKEND_DIR, "alembic.ini"))
    cfg.set_main_option("script_location", os.path.join(BACKEND_DIR, "alembic"))
    cfg.attributes["url"] = os.environ["DATABASE_URL"]
    return cfg


@pytest.fixture(scope="session")
def migrated_db():
    cfg = alembic_config()
    command.downgrade(cfg, "base")
    command.upgrade(cfg, "head")
    yield
    engine.dispose()


@pytest.fixture
def clean_tables(migrated_db):
    """Only tests that touch the database use this (via `client` or `db`), so the pure rules tests need no Docker."""
    yield
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE players CASCADE"))


class _FakeJwks:
    """Stands in for PyJWKClient: returns the test public key, like Supabase's JWKS endpoint would."""

    class _Key:
        key = SIGNING_KEY.public_key()

    def get_signing_key_from_jwt(self, token: str):
        if jwt.get_unverified_header(token).get("kid") != "test-kid":
            raise jwt.PyJWKClientError("Unable to find a signing key that matches")
        return self._Key()


@pytest.fixture(autouse=True)
def fake_jwks(monkeypatch):
    monkeypatch.setattr(auth, "get_jwks_client", lambda url: _FakeJwks())


def make_token(
    sub: uuid.UUID | str | None = None,
    *,
    key=SIGNING_KEY,
    alg: str = "ES256",
    kid: str = "test-kid",
    aud: str = "authenticated",
    iss: str = ISSUER,
    expires_in: int = 3600,
) -> str:
    now = int(time.time())
    claims = {
        "sub": str(sub or uuid.uuid4()),
        "aud": aud,
        "iss": iss,
        "iat": now,
        "exp": now + expires_in,
        "role": "authenticated",
    }
    return jwt.encode(claims, key, algorithm=alg, headers={"kid": kid})


@pytest.fixture
def client(clean_tables):
    get_settings.cache_clear()
    with TestClient(app) as c:
        yield c


@pytest.fixture
def db(clean_tables):
    s = SessionLocal()
    yield s
    s.close()
