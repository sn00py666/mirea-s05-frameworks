"""Проверки справочника, специализации и ограничения нагрузки."""

import pytest

from specialists import (
    active_count, add_specialist, available_specialists,
    check_specialist_capacity, find_specialist, sort_specialists,
)
from tickets import assign_ticket, cancel_ticket, create_ticket


def test_catalog_search_and_sort(specialists):
    new_id = add_specialist(specialists, "  Второй техник  ",
                            ["hardware", "hardware"], 2)
    assert new_id == 3
    assert specialists[3]["categories"] == ["hardware"]
    assert len(find_specialist(specialists, "ТЕХНИК")) == 2
    assert sort_specialists(specialists)[0]["name"] == "Администратор"


@pytest.mark.parametrize("name,categories,limit", [
    (" ", ["hardware"], 1), ("Техник", [], 1),
    ("Техник", ["unknown"], 1), ("Техник", ["hardware"], 0),
])
def test_invalid_specialist(name, categories, limit):
    result = {}
    with pytest.raises(ValueError):
        add_specialist(result, name, categories, limit)
    assert result == {}


def test_limit_and_release(tickets, specialists):
    assign_ticket(tickets, specialists, 1, 1)
    assert active_count(tickets, 1) == 1
    assert not check_specialist_capacity(specialists, tickets, 1)
    assert list(available_specialists(specialists, tickets, "hardware")) == []
    ticket_id = create_ticket(tickets, "Сканер", "Не сканирует документы",
                              "hardware", 1, False)
    with pytest.raises(ValueError):
        assign_ticket(tickets, specialists, ticket_id, 1)
    cancel_ticket(tickets, 1)
    assign_ticket(tickets, specialists, ticket_id, 1)
    assert active_count(tickets, 1) == 1
