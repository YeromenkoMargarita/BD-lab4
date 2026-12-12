import argparse

from app.db import Session
from app.repository import WeatherRepository
from app.service import load_csv


def main():
    parser = argparse.ArgumentParser(description="Погодна база: консоль")
    sub = parser.add_subparsers(dest="command", required=True)

    p_load = sub.add_parser("load", help="завантажити CSV у базу")
    p_load.add_argument("--csv", required=True)
    p_load.add_argument("--limit", type=int, help="скільки рядків взяти (для швидкої перевірки)")

    sub.add_parser("count", help="скільки рядків у базі")

    args = parser.parse_args()
    with Session() as session:
        if args.command == "load":
            loaded, skipped = load_csv(session, args.csv, args.limit)
            print(f"Завантажено рядків: {loaded}, пропущено: {skipped}")
        elif args.command == "count":
            repo = WeatherRepository(session)
            print("Рядків у weather:", repo.count(), "| у astro:", repo.count_astro())


if __name__ == "__main__":
    main()
