import uuid
from datetime import UTC, datetime

import pytest
from alembic import command
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from app.db import engine
from app.models import ALL_TABLES, DailyQuest, Domain, Player, XpEntry
from tests.conftest import alembic_config


def test_all_tables_exist(migrated_db):
    names = set(inspect(engine).get_table_names())
    assert set(ALL_TABLES) <= names


def test_rls_enabled_on_every_table(migrated_db):
    # Blocks Supabase's public Data API: only the backend's own DB role can read or write.
    with engine.connect() as conn:
        rows = conn.execute(
            text("SELECT relname, relrowsecurity FROM pg_class WHERE relname = ANY(:t) AND relkind = 'r'"),
            {"t": ALL_TABLES},
        ).all()
    assert {r[0] for r in rows} == set(ALL_TABLES)
    assert all(r[1] for r in rows), [r[0] for r in rows if not r[1]]


def test_migration_down_and_up_again(migrated_db):
    cfg = alembic_config()
    command.downgrade(cfg, "base")
    assert not set(ALL_TABLES) & set(inspect(engine).get_table_names())
    command.upgrade(cfg, "head")
    assert set(ALL_TABLES) <= set(inspect(engine).get_table_names())


def _player(db, **kw) -> Player:
    p = Player(id=uuid.uuid4(), **kw)
    db.add(p)
    db.flush()
    return p


def test_deleting_a_player_deletes_everything(db):
    p = _player(db)
    d = Domain(player_id=p.id, name="Health", weight=5)
    db.add(d)
    db.flush()
    db.add(DailyQuest(player_id=p.id, domain_id=d.id, name="Run", rank="C"))
    db.commit()
    db.delete(p)
    db.commit()
    assert db.query(Domain).count() == 0
    assert db.query(DailyQuest).count() == 0


def test_deleting_a_domain_wipes_its_history(db):
    p = _player(db)
    keep = Domain(player_id=p.id, name="Career", weight=8)
    gone = Domain(player_id=p.id, name="Health", weight=5)
    db.add_all([keep, gone])
    db.flush()
    now = datetime.now(UTC)
    for d in (keep, gone):
        db.add(DailyQuest(player_id=p.id, domain_id=d.id, name="q", rank="E"))
        db.add(XpEntry(player_id=p.id, domain_id=d.id, at=now, source="daily", name="q", amount=15, level_after=1))
    db.commit()
    db.delete(gone)
    db.commit()
    assert {q.domain_id for q in db.query(DailyQuest)} == {keep.id}
    assert {x.domain_id for x in db.query(XpEntry)} == {keep.id}


@pytest.mark.parametrize(
    "make",
    [
        lambda pid, did: Player(id=uuid.uuid4(), drachmae=-1),
        lambda pid, did: Domain(player_id=pid, name="x", weight=11),
        lambda pid, did: Domain(player_id=pid, name="x", weight=5, level=101),
        lambda pid, did: DailyQuest(player_id=pid, domain_id=did, name="x", rank="B"),
    ],
    ids=["negative-drachmae", "weight-over-10", "level-over-100", "daily-rank-B"],
)
def test_rules_enforced_by_the_database(db, make):
    p = _player(db)
    d = Domain(player_id=p.id, name="Health", weight=5)
    db.add(d)
    db.commit()
    db.add(make(p.id, d.id))
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()
