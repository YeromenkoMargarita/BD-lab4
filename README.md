# Лабораторна 4. Міграція бази даних

Єрьоменко Маргарита, КМ-42. Варіант 4: схід і захід сонця та місяця.

Погодний датасет з Kaggle ([Global Weather Repository](https://www.kaggle.com/datasets/nelgiriyewithana/global-weather-repository)) завантажується в базу. Таблиці описані через ORM (SQLAlchemy), структура бази змінюється міграціями (Alembic). Бази: PostgreSQL і MySQL.

## Що де

- `app/models.py` — таблиці
- `app/repository.py` — запити до бази
- `app/service.py` — завантаження CSV, формула «чи варто виходити на вулицю», пошук
- `app/cli.py` — консоль
- `migrations/versions/` — міграції

## Гілки

- `stage-1` — одна таблиця з погодою
- `stage-2` — схід і захід винесені в окрему таблицю
- `stage-3` — колонка «чи варто виходити на вулицю»
- `stage-4` — пошук за країною і датою, перенесення в MySQL

## Запуск

```
pip install -r requirements.txt
set DATABASE_URL=postgresql+psycopg2://postgres:ПАРОЛЬ@localhost:5432/weather_lab
alembic upgrade head
python -m app.cli load --csv GlobalWeatherRepository.csv
python -m app.cli search --country Ukraine --date 2024-12-01
```

Для MySQL: у `DATABASE_URL` адреса MySQL, потім `alembic upgrade head` і
`python -m app.cli transfer --source <адреса Postgres> --target <адреса MySQL>`.
