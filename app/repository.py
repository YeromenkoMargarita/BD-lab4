from datetime import timedelta

from sqlalchemy import func, select

from app.models import Astro, Weather


class WeatherRepository:
    """Шар доступу до даних: тільки запити до бази, без логіки."""

    def __init__(self, session):
        self.session = session

    def add_many(self, items):
        # items: список об'єктів Weather (разом з їхнім Astro); id проставить база
        self.session.add_all(items)
        self.session.flush()

    def count(self):
        return self.session.scalar(select(func.count()).select_from(Weather))

    def count_astro(self):
        return self.session.scalar(select(func.count()).select_from(Astro))

    def find(self, country, day, city=None):
        """Усі вимірювання в країні за день (і, якщо треба, в конкретному місті)."""
        query = (
            select(Weather, Astro)
            .join(Astro, Astro.weather_id == Weather.id)
            .where(func.lower(Weather.country) == country.lower())
            .where(Weather.last_updated >= day, Weather.last_updated < day + timedelta(days=1))
            .order_by(Weather.location_name, Weather.last_updated)
        )
        if city:
            query = query.where(func.lower(Weather.location_name) == city.lower())
        return self.session.execute(query).all()
