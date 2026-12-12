import argparse
import sys
from datetime import datetime

from app.db import Session, make_engine
from app.repository import WeatherRepository
from app.service import NotEmptyError, load_csv, search, transfer


def print_results(rows):
    if not rows:
        print("Нічого не знайдено.")
        return
    for w, a in rows:
        print(f"\n{w.location_name}, {w.country} — {w.last_updated:%Y-%m-%d %H:%M}")
        print(f"  Погода:      {w.condition_text}, {w.temperature_celsius} °C")
        print(f"  Вітер:       {w.wind_kph} км/год, {w.wind_degree}° ({w.wind_direction.value})")
        print(f"  Сонце:       схід {a.sunrise:%H:%M}, захід {a.sunset:%H:%M}")
        moonrise = a.moonrise.strftime("%H:%M") if a.moonrise else "не сходить"
        moonset = a.moonset.strftime("%H:%M") if a.moonset else "не заходить"
        print(f"  Місяць:      схід {moonrise}, захід {moonset}, {a.moon_phase}, освітлений на {a.moon_illumination} %")
        print(f"  Виходити на вулицю: {'так' if a.go_outside else 'ні'}")
    print(f"\nЗнайдено записів: {len(rows)}")


def main():
    parser = argparse.ArgumentParser(description="Погодна база: консоль")
    sub = parser.add_subparsers(dest="command", required=True)

    p_load = sub.add_parser("load", help="завантажити CSV у базу")
    p_load.add_argument("--csv", required=True)
    p_load.add_argument("--limit", type=int, help="скільки рядків взяти (для швидкої перевірки)")
    p_load.add_argument("--append", action="store_true", help="дописати рядки, навіть якщо база вже не порожня")

    sub.add_parser("count", help="скільки рядків у базі")

    p_search = sub.add_parser("search", help="погода за країною і датою")
    p_search.add_argument("--country", required=True)
    p_search.add_argument("--date", required=True, help="РРРР-ММ-ДД")
    p_search.add_argument("--city", help="місто (необов'язково)")

    p_transfer = sub.add_parser("transfer", help="скопіювати дані з однієї бази в іншу")
    p_transfer.add_argument("--source", required=True, help="адреса бази, звідки копіюємо")
    p_transfer.add_argument("--target", required=True, help="адреса бази, куди копіюємо")

    args = parser.parse_args()

    try:
        run(args)
    except NotEmptyError as err:
        print("Помилка:", err)
        sys.exit(1)


def run(args):
    if args.command == "transfer":
        copied = transfer(make_engine(args.source), make_engine(args.target))
        print("Скопійовано:", copied)
        return

    with Session() as session:
        if args.command == "load":
            loaded, skipped = load_csv(session, args.csv, args.limit, append=args.append)
            print(f"Завантажено рядків: {loaded}, пропущено: {skipped}")
        elif args.command == "count":
            repo = WeatherRepository(session)
            print("Рядків у weather:", repo.count(), "| у astro:", repo.count_astro())
        elif args.command == "search":
            day = datetime.strptime(args.date, "%Y-%m-%d")
            print_results(search(session, args.country, day, args.city))


if __name__ == "__main__":
    main()
