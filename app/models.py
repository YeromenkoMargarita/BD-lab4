import enum
from datetime import datetime, time

from sqlalchemy import DateTime, Enum, Float, Integer, String, Time
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class WindDirection(enum.Enum):
    N = "N"
    NNE = "NNE"
    NE = "NE"
    ENE = "ENE"
    E = "E"
    ESE = "ESE"
    SE = "SE"
    SSE = "SSE"
    S = "S"
    SSW = "SSW"
    SW = "SW"
    WSW = "WSW"
    W = "W"
    WNW = "WNW"
    NW = "NW"
    NNW = "NNW"


class Weather(Base):
    """Одне вимірювання погоди. Описані тільки потрібні колонки, решта CSV не використовується."""
    __tablename__ = "weather"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    country: Mapped[str] = mapped_column(String(100))                    # текст
    location_name: Mapped[str] = mapped_column(String(100))
    last_updated: Mapped[datetime] = mapped_column(DateTime)             # дата (і час) вимірювання
    temperature_celsius: Mapped[float] = mapped_column(Float)
    condition_text: Mapped[str] = mapped_column(String(100))
    wind_kph: Mapped[float] = mapped_column(Float)                       # дробове число
    wind_degree: Mapped[int] = mapped_column(Integer)                    # ціле число
    wind_direction: Mapped[WindDirection] = mapped_column(Enum(WindDirection, name="wind_direction"))  # enum

    # категорія варіанта 4: схід і захід небесних тіл
    sunrise: Mapped[time] = mapped_column(Time)                          # час
    sunset: Mapped[time] = mapped_column(Time)
    moonrise: Mapped[time | None] = mapped_column(Time, nullable=True)   # буває "No moonrise"
    moonset: Mapped[time | None] = mapped_column(Time, nullable=True)
    moon_phase: Mapped[str] = mapped_column(String(20))
    moon_illumination: Mapped[int] = mapped_column(Integer)              # 0-100 %
