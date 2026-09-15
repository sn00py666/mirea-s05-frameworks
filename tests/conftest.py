"""Изолированные исходные данные тестов."""

from datetime import datetime

import pytest

from specialists import add_specialist
from tickets import create_ticket


@pytest.fixture
def specialists():
    result = {}
    add_specialist(result, "Техник", ["hardware"], 1)
    add_specialist(result, "Администратор", ["software", "network"], 2)
    return result


@pytest.fixture
def tickets():
    result = []
    create_ticket(result, "Принтер", "Не печатает документы", "hardware",
                  12, False, created_at=datetime(2026, 9, 15, 10, 0))
    create_ticket(result, "Интернет", "Нет доступа к учебному серверу",
                  "network", 20, True,
                  created_at=datetime(2026, 9, 16, 10, 0))
    return result
