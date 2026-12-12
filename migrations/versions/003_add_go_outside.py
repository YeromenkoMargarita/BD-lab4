"""Етап 3, крок 1: нова колонка astro.go_outside ("Чи варто виходити на вулицю").

Колонку додаємо БЕЗ значення за замовчуванням і nullable: у вже наявних рядках буде NULL,
тобто "ще не пораховано". Якби поставили default false, не можна було б відрізнити
"ні, не варто" від "ще не рахували".

Revision ID: 003
Revises: 002
"""
from alembic import op
import sqlalchemy as sa

revision = "003"
down_revision = "002"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("astro", sa.Column("go_outside", sa.Boolean, nullable=True))


def downgrade():
    op.drop_column("astro", "go_outside")
