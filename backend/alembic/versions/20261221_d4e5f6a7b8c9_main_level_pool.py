"""main level XP pool

The main level gets its own XP (quests add to it, scaled by their domain's weight) instead of being the weighted
average of the domains. Each existing player starts from the level and XP the average gave them, so nobody's level
or rank changes when this runs.

Revision ID: d4e5f6a7b8c9
Revises: c3d4e5f6a7b8
"""

import sqlalchemy as sa
from alembic import op

from app.game.levels import main_from_domains

revision = "d4e5f6a7b8c9"
down_revision = "c3d4e5f6a7b8"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("players", sa.Column("main_level", sa.Integer(), server_default="1", nullable=False))
    op.add_column("players", sa.Column("main_xp", sa.Integer(), server_default="0", nullable=False))
    conn = op.get_bind()
    rows = conn.execute(sa.text("SELECT player_id, weight, level, xp FROM domains")).all()
    by_player: dict = {}
    for pid, weight, level, xp in rows:
        by_player.setdefault(pid, []).append({"weight": weight, "level": level, "xp": xp})
    for pid, domains in by_player.items():
        m = main_from_domains(domains)
        conn.execute(
            sa.text("UPDATE players SET main_level = :l, main_xp = :x WHERE id = :p"),
            {"l": m["level"], "x": m["xp"], "p": pid},
        )


def downgrade() -> None:
    op.drop_column("players", "main_xp")
    op.drop_column("players", "main_level")
