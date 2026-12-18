"""avatar stored in the database; day records get a numeric id and a non-unique date

Revision ID: a1b2c3d4e5f6
Revises: 37cbb56390ab
Create Date: 2026-12-18 12:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "a1b2c3d4e5f6"
down_revision: str | None = "37cbb56390ab"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.drop_column("players", "avatar_path")
    op.add_column("players", sa.Column("avatar_image", sa.LargeBinary(), nullable=True))

    # No data exists yet (the API is new), so the two history tables are simply rebuilt.
    op.drop_table("day_record_quests")
    op.drop_table("day_records")
    op.create_table(
        "day_records",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("player_id", sa.UUID(), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.ForeignKeyConstraint(["player_id"], ["players.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_day_records_player_id"), "day_records", ["player_id"], unique=False)
    op.create_index(op.f("ix_day_records_date"), "day_records", ["date"], unique=False)
    op.create_table(
        "day_record_quests",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("day_record_id", sa.BigInteger(), nullable=False),
        sa.Column("domain_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("rank", sa.String(length=1), nullable=False),
        sa.Column("done", sa.Boolean(), nullable=False),
        sa.Column("xp", sa.Integer(), nullable=False),
        sa.CheckConstraint("rank IN ('E','D','C')", name="day_quest_rank"),
        sa.ForeignKeyConstraint(["day_record_id"], ["day_records.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["domain_id"], ["domains.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_day_record_quests_day_record_id"), "day_record_quests", ["day_record_id"], unique=False)
    # Same lock-down as every table: the public Data API gets no access.
    op.execute("ALTER TABLE day_records ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE day_record_quests ENABLE ROW LEVEL SECURITY")


def downgrade() -> None:
    op.drop_table("day_record_quests")
    op.drop_table("day_records")
    op.create_table(
        "day_records",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("player_id", sa.UUID(), nullable=False),
        sa.Column("date", sa.Date(), nullable=False),
        sa.ForeignKeyConstraint(["player_id"], ["players.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("player_id", "date", name="one_record_per_day"),
    )
    op.create_index(op.f("ix_day_records_player_id"), "day_records", ["player_id"], unique=False)
    op.create_table(
        "day_record_quests",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("day_record_id", sa.UUID(), nullable=False),
        sa.Column("domain_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("rank", sa.String(length=1), nullable=False),
        sa.Column("done", sa.Boolean(), nullable=False),
        sa.Column("xp", sa.Integer(), nullable=False),
        sa.CheckConstraint("rank IN ('E','D','C')", name="day_quest_rank"),
        sa.ForeignKeyConstraint(["day_record_id"], ["day_records.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["domain_id"], ["domains.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_day_record_quests_day_record_id"), "day_record_quests", ["day_record_id"], unique=False)
    op.execute("ALTER TABLE day_records ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE day_record_quests ENABLE ROW LEVEL SECURITY")
    op.drop_column("players", "avatar_image")
    op.add_column("players", sa.Column("avatar_path", sa.Text(), nullable=True))
