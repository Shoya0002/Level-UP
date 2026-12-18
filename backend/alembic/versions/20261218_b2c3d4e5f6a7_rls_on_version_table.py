"""row level security on Alembic's own version table

Supabase exposes every table in the public schema through its Data API. All game tables already have row level
security with no policies (nothing is readable there); this closes the same door on the migration bookkeeping table.
The API connects as the table owner, which is not affected by row level security.

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
"""

from alembic import op

revision = "b2c3d4e5f6a7"
down_revision = "a1b2c3d4e5f6"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("ALTER TABLE alembic_version ENABLE ROW LEVEL SECURITY")


def downgrade() -> None:
    op.execute("ALTER TABLE alembic_version DISABLE ROW LEVEL SECURITY")
