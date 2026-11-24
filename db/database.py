"""Подключение к базе ПР7, отдельной от Django ORM."""

import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "technical_tickets.sqlite"


def connect(path: Path = DB_PATH) -> sqlite3.Connection:
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.create_function("casefold", 1, str.casefold)
    return connection


def read(sql: str, parameters: tuple = ()) -> list[sqlite3.Row]:
    with closing(connect()) as connection:
        return connection.execute(sql, parameters).fetchall()
