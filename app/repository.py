from sqlalchemy import func, insert, select

from app.models import Weather


class WeatherRepository:
    """Шар доступу до даних: тільки запити до бази, без логіки."""

    def __init__(self, session):
        self.session = session

    def add_many(self, rows):
        if rows:
            self.session.execute(insert(Weather), rows)

    def count(self):
        return self.session.scalar(select(func.count()).select_from(Weather))
