"""Етап 2: рефакторинг. Колонки сходу-заходу небесних тіл переносимо з weather в окрему таблицю astro.

Порядок важливий, щоб не втратити дані:
1) створити таблицю astro;
2) скопіювати в неї дані з weather (INSERT ... SELECT);
3) тільки після цього видалити старі колонки з weather.

Revision ID: 002
Revises: 001
"""
from alembic import op
import sqlalchemy as sa

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None

ASTRO_COLUMNS = ["sunrise", "sunset", "moonrise", "moonset", "moon_phase", "moon_illumination"]


def upgrade():
    op.create_table(
        "astro",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("weather_id", sa.Integer, sa.ForeignKey("weather.id", ondelete="CASCADE"),
                  nullable=False, unique=True),
        sa.Column("sunrise", sa.Time, nullable=False),
        sa.Column("sunset", sa.Time, nullable=False),
        sa.Column("moonrise", sa.Time, nullable=True),
        sa.Column("moonset", sa.Time, nullable=True),
        sa.Column("moon_phase", sa.String(20), nullable=False),
        sa.Column("moon_illumination", sa.Integer, nullable=False),
    )

    cols = ", ".join(ASTRO_COLUMNS)
    op.execute(f"INSERT INTO astro (weather_id, {cols}) SELECT id, {cols} FROM weather")

    for col in ASTRO_COLUMNS:
        op.drop_column("weather", col)


def downgrade():
    # повертаємо колонки в weather (поки що nullable), переносимо дані назад і видаляємо astro
    op.add_column("weather", sa.Column("sunrise", sa.Time, nullable=True))
    op.add_column("weather", sa.Column("sunset", sa.Time, nullable=True))
    op.add_column("weather", sa.Column("moonrise", sa.Time, nullable=True))
    op.add_column("weather", sa.Column("moonset", sa.Time, nullable=True))
    op.add_column("weather", sa.Column("moon_phase", sa.String(20), nullable=True))
    op.add_column("weather", sa.Column("moon_illumination", sa.Integer, nullable=True))

    # підзапит працює однаково і в Postgres, і в MySQL
    sets = ", ".join(f"{c} = (SELECT a.{c} FROM astro a WHERE a.weather_id = weather.id)" for c in ASTRO_COLUMNS)
    op.execute(f"UPDATE weather SET {sets}")

    for col, type_ in [("sunrise", sa.Time()), ("sunset", sa.Time()),
                       ("moon_phase", sa.String(20)), ("moon_illumination", sa.Integer())]:
        op.alter_column("weather", col, existing_type=type_, nullable=False)

    op.drop_table("astro")
