import csv
from datetime import datetime

from app.models import Astro, Weather, WindDirection
from app.repository import WeatherRepository


def parse_time(text):
    """'06:48 AM' -> time; 'No moonrise' / 'No moonset' -> None."""
    try:
        return datetime.strptime(text.strip(), "%I:%M %p").time()
    except ValueError:
        return None


ASTRO_COLUMNS = ("sunrise", "sunset", "moonrise", "moonset", "moon_phase", "moon_illumination")


def parse_row(r):
    """Рядок CSV -> словник з колонками моделей (або None, якщо рядок зіпсований)."""
    try:
        return {
            "country": r["country"],
            "location_name": r["location_name"],
            "last_updated": datetime.strptime(r["last_updated"], "%Y-%m-%d %H:%M"),
            "temperature_celsius": float(r["temperature_celsius"]),
            "condition_text": r["condition_text"],
            "wind_kph": float(r["wind_kph"]),
            "wind_degree": int(r["wind_degree"]),
            "wind_direction": WindDirection(r["wind_direction"]),
            "sunrise": parse_time(r["sunrise"]),
            "sunset": parse_time(r["sunset"]),
            "moonrise": parse_time(r["moonrise"]),
            "moonset": parse_time(r["moonset"]),
            "moon_phase": r["moon_phase"],
            "moon_illumination": int(float(r["moon_illumination"])),
        }
    except (KeyError, ValueError):
        return None


def make_weather(row):
    """Словник -> об'єкт Weather з прив'язаним Astro."""
    astro = Astro(**{k: row.pop(k) for k in ASTRO_COLUMNS})
    return Weather(**row, astro=astro)


def load_csv(session, path, limit=None, batch_size=5000):
    """Читає CSV і записує рядки в базу пачками."""
    repo = WeatherRepository(session)
    batch, loaded, skipped = [], 0, 0
    with open(path, encoding="utf-8") as f:
        for i, r in enumerate(csv.DictReader(f)):
            if limit is not None and i >= limit:
                break
            row = parse_row(r)
            if row is None:
                skipped += 1
                continue
            batch.append(make_weather(row))
            if len(batch) == batch_size:
                loaded += save_batch(session, repo, batch)
                batch = []
    loaded += save_batch(session, repo, batch)
    return loaded, skipped


def save_batch(session, repo, batch):
    repo.add_many(batch)
    session.commit()
    session.expunge_all()  # щоб не тримати в пам'яті вже записані об'єкти
    return len(batch)
