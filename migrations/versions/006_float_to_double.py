"""Етап 4: підготовка до MySQL. Дробові колонки робимо double precision.

У Postgres FLOAT — це вже 8-байтове double precision, а в MySQL FLOAT — 4-байтове число,
і 17.8 там зберігається як 17.799999. Щоб дві бази були однакові, явно задаємо Float(53):
у Postgres це double precision, у MySQL — DOUBLE.

Revision ID: 006
Revises: 005
"""
from alembic import op
import sqlalchemy as sa

revision = "006"
down_revision = "005"
branch_labels = None
depends_on = None

COLUMNS = ["temperature_celsius", "wind_kph"]


def upgrade():
    for col in COLUMNS:
        op.alter_column("weather", col, existing_type=sa.Float(), type_=sa.Float(53), existing_nullable=False)


def downgrade():
    for col in COLUMNS:
        op.alter_column("weather", col, existing_type=sa.Float(53), type_=sa.Float(), existing_nullable=False)
