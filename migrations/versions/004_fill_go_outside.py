"""Етап 3, крок 2: міграція даних — заповнюємо go_outside за формулою з сервісного шару.

Формула лежить в app/service.py (should_go_outside), тут ми її тільки викликаємо,
щоб і міграція, і завантаження нових рядків рахували однаково.

Revision ID: 004
Revises: 003
"""
import os
import sys

from alembic import context, op
import sqlalchemy as sa

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from app.service import should_go_outside  # noqa: E402

revision = "004"
down_revision = "003"
branch_labels = None
depends_on = None

CHUNK = 1000


def upgrade():
    if context.is_offline_mode():
        op.execute("-- 004: go_outside заповнюється з Python (should_go_outside), в режимі --sql не виконується")
        return

    bind = op.get_bind()
    rows = bind.execute(sa.text(
        "SELECT a.id, w.last_updated, a.sunrise, a.sunset, a.moonrise, a.moonset, a.moon_illumination "
        "FROM astro a JOIN weather w ON w.id = a.weather_id"
    )).all()

    yes, no = [], []
    for r in rows:
        (yes if should_go_outside(*r[1:]) else no).append(r[0])

    update = sa.text("UPDATE astro SET go_outside = :value WHERE id IN :ids").bindparams(
        sa.bindparam("ids", expanding=True))
    for value, ids in ((True, yes), (False, no)):
        for i in range(0, len(ids), CHUNK):
            bind.execute(update, {"value": value, "ids": ids[i:i + CHUNK]})


def downgrade():
    op.execute("UPDATE astro SET go_outside = NULL")
