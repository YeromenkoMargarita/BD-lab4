"""Етап 1: одна таблиця weather з усіма вибраними колонками.

Revision ID: 001
Revises:
"""
from alembic import op
import sqlalchemy as sa

revision = "001"
down_revision = None
branch_labels = None
depends_on = None

WIND_DIRECTIONS = ("N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
                   "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW")


def upgrade():
    op.create_table(
        "weather",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("country", sa.String(100), nullable=False),
        sa.Column("location_name", sa.String(100), nullable=False),
        sa.Column("last_updated", sa.DateTime, nullable=False),
        sa.Column("temperature_celsius", sa.Float, nullable=False),
        sa.Column("condition_text", sa.String(100), nullable=False),
        sa.Column("wind_kph", sa.Float, nullable=False),
        sa.Column("wind_degree", sa.Integer, nullable=False),
        sa.Column("wind_direction", sa.Enum(*WIND_DIRECTIONS, name="wind_direction"), nullable=False),
        sa.Column("sunrise", sa.Time, nullable=False),
        sa.Column("sunset", sa.Time, nullable=False),
        sa.Column("moonrise", sa.Time, nullable=True),
        sa.Column("moonset", sa.Time, nullable=True),
        sa.Column("moon_phase", sa.String(20), nullable=False),
        sa.Column("moon_illumination", sa.Integer, nullable=False),
    )
    op.create_index("ix_weather_country_date", "weather", ["country", "last_updated"])


def downgrade():
    op.drop_index("ix_weather_country_date", table_name="weather")
    op.drop_table("weather")
    if op.get_context().dialect.name == "postgresql":
        op.execute("DROP TYPE IF EXISTS wind_direction")  # у Postgres enum — окремий тип, у MySQL його немає
