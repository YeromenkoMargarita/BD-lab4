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
