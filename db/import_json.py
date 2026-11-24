"""Проверить исходный JSON и загрузить записи с сохранением ID."""

import argparse
from contextlib import closing
from dataclasses import astuple
from pathlib import Path

from storage import load_specialists, load_tickets, validate_links

from .database import DB_PATH, ROOT, connect

CATEGORIES = {
    "hardware": "Оборудование",
    "software": "Программное обеспечение",
    "network": "Сеть",
}


def import_json(source: Path, destination: Path) -> tuple[int, int]:
    paths = [source / name for name in ("tickets.json", "specialists.json")]
    if not all(path.is_file() for path in paths):
        raise ValueError("Укажите каталог с tickets.json и specialists.json")
    tickets = load_tickets(paths[0])
    specialists = load_specialists(paths[1])
    validate_links(tickets, specialists)
    with closing(connect(destination)) as connection:
        connection.executescript((ROOT / "sql/schema.sql").read_text())
        with connection:
            connection.execute("DELETE FROM tickets")
            connection.execute("DELETE FROM specialist_categories")
            connection.execute("DELETE FROM specialists")
            connection.executemany(
                "INSERT OR IGNORE INTO categories VALUES (?, ?)",
                CATEGORIES.items(),
            )
            connection.executemany(
                "INSERT INTO specialists VALUES (?, ?, ?)",
                ((s.id, s.name, s.max_active) for s in specialists.values()),
            )
            connection.executemany(
                "INSERT INTO specialist_categories VALUES (?, ?)",
                ((s.id, c) for s in specialists.values()
                 for c in s.categories),
            )
            connection.executemany(
                "INSERT INTO tickets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                map(astuple, tickets),
            )
    return len(tickets), len(specialists)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "data")
    parser.add_argument("--destination", type=Path, default=DB_PATH)
    args = parser.parse_args()
    ticket_count, specialist_count = import_json(args.source, args.destination)
    print(f"Импорт: {ticket_count} заявок, {specialist_count} специалистов")


if __name__ == "__main__":
    main()
