import csv
from datetime import datetime, time, timedelta

from sqlalchemy import func, insert, select, text

from app.models import Astro, Weather, WindDirection
from app.repository import WeatherRepository


class NotEmptyError(Exception):
    """База вже містить дані, тому повторне завантаження чи перенесення їх зіпсує."""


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


def to_time(value):
    """MySQL (pymysql) віддає TIME як timedelta, Postgres — як time. Зводимо до time."""
    if isinstance(value, timedelta):
        seconds = int(value.total_seconds())
        return time(seconds // 3600, seconds % 3600 // 60, seconds % 60)
    return value


def moon_is_up(t, moonrise, moonset):
    if moonrise is None or moonset is None:
        return False
    if moonrise < moonset:                 # зійшов і зайшов в один день
        return moonrise <= t < moonset
    return t >= moonrise or t < moonset    # заходить уже після півночі


def should_go_outside(moment, sunrise, sunset, moonrise, moonset, moon_illumination):
    """Чи варто виходити на вулицю (формула для варіанта 4).

    Так, якщо в момент вимірювання світить сонце (між сходом і заходом).
    Вночі — тільки якщо місяць над горизонтом і освітлений хоча б на 50 %, тобто надворі не темно.
    """
    t = moment.time()
    sunrise, sunset, moonrise, moonset = map(to_time, (sunrise, sunset, moonrise, moonset))
    if sunrise <= t < sunset:
        return True
    return moon_illumination >= 50 and moon_is_up(t, moonrise, moonset)


def make_weather(row):
    """Словник -> об'єкт Weather з прив'язаним Astro (і порахованою колонкою go_outside)."""
    astro = Astro(**{k: row.pop(k) for k in ASTRO_COLUMNS})
    astro.go_outside = should_go_outside(row["last_updated"], astro.sunrise, astro.sunset,
                                         astro.moonrise, astro.moonset, astro.moon_illumination)
    return Weather(**row, astro=astro)


def load_csv(session, path, limit=None, batch_size=5000, append=False):
    """Читає CSV і записує рядки в базу пачками.

    Якщо в базі вже є дані, нічого не завантажує (інакше ті самі рядки з'явилися б двічі).
    append=True дозволяє все одно дописати рядки, наприклад з нового файлу.
    """
    repo = WeatherRepository(session)
    already = repo.count()
    if already > 0 and not append:
        raise NotEmptyError(f"Рядків у базі вже: {already}, повторне завантаження їх продублює. "
                            "Щоб усе одно дописати рядки з файлу, додайте --append.")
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


def search(session, country, day, city=None):
    """Пошук для користувача: країна + дата (+ місто)."""
    return WeatherRepository(session).find(country, day, city)


def transfer(source_engine, target_engine, chunk=5000):
    """Копіює всі дані з однієї бази в іншу (наприклад, з Postgres у MySQL).

    Структуру в цільовій базі заздалегідь створюють ті самі міграції: alembic upgrade head.
    id копіюються як є, тому зв'язки astro.weather_id не ламаються.
    Копіюємо тільки в порожню базу: якщо там уже є рядки, їхні id збіглися б з тими, що переносимо.
    """
    copied = {}
    with source_engine.connect() as src, target_engine.begin() as dst:
        already = dst.scalar(select(func.count()).select_from(Weather.__table__))
        if already > 0:
            raise NotEmptyError(f"Цільова база не порожня (рядків у weather: {already}). "
                                "Переносити можна тільки в порожню базу після alembic upgrade head.")
        for table in (Weather.__table__, Astro.__table__):  # спочатку weather, бо astro посилається на неї
            result = src.execution_options(stream_results=True).execute(select(table).order_by(table.c.id))
            copied[table.name] = 0
            while rows := result.fetchmany(chunk):
                dst.execute(insert(table), [dict(r._mapping) for r in rows])
                copied[table.name] += len(rows)
        if target_engine.dialect.name == "postgresql":
            # у Postgres лічильник id не рухається сам, коли id вставляють явно
            for table in ("weather", "astro"):
                dst.execute(text(f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), "
                                 f"COALESCE((SELECT MAX(id) FROM {table}), 1))"))
    return copied
