"""Етап 3, крок 3: тепер, коли всі рядки заповнені, забороняємо NULL у go_outside.

Revision ID: 005
Revises: 004
"""
from alembic import op
import sqlalchemy as sa

revision = "005"
down_revision = "004"
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column("astro", "go_outside", existing_type=sa.Boolean(), nullable=False)


def downgrade():
    op.alter_column("astro", "go_outside", existing_type=sa.Boolean(), nullable=True)
