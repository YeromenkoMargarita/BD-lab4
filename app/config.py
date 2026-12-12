import os

# Адреса бази береться зі змінної середовища DATABASE_URL.
# Postgres: postgresql+psycopg2://postgres:ПАРОЛЬ@localhost:5432/weather_lab
# MySQL:    mysql+pymysql://root:ПАРОЛЬ@localhost:3306/weather_lab
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:postgres@localhost:5432/weather_lab",
)
