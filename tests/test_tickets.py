"""Проверка правил приоритета, жизненного цикла и поиска."""

from copy import deepcopy
from datetime import date

import pytest

from tickets import (
    assign_ticket, can_register_ticket, cancel_ticket, change_status,
    create_ticket, filter_tickets, find_tickets, get_ticket, get_ticket_status,
    select_priority, sort_tickets, ticket_statistics,
)


@pytest.mark.parametrize("users,stopped,expected", [
    (0, False, "low"), (4, False, "low"), (5, False, "medium"),
    (19, False, "medium"), (20, False, "high"), (1, True, "high"),
])
def test_priority_boundaries(users, stopped, expected):
    assert select_priority(users, stopped) == expected


@pytest.mark.parametrize("title,description,expected", [
    ("abc", "0123456789", True), ("ab", "0123456789", False),
    ("abc", "012345678", False), ("   ", "Описание проблемы", False),
])
def test_registration_boundaries(title, description, expected):
    assert can_register_ticket(title, description) is expected


@pytest.mark.parametrize("users,stopped,category", [
    (-1, False, "hardware"), (True, False, "hardware"),
    (1, "нет", "hardware"), (1, False, "unknown"),
])
def test_bad_creation_does_not_change_list(tickets, users, stopped, category):
    before = deepcopy(tickets)
    with pytest.raises(ValueError):
        create_ticket(tickets, "Тема", "Длинное описание", category,
                      users, stopped)
    assert tickets == before


def test_ticket_lifecycle(tickets, specialists):
    assign_ticket(tickets, specialists, 1, 1)
    assert get_ticket(tickets, 1)["status"] == "in_progress"
    assert get_ticket(tickets, 1)["assigned_to"] == 1
    change_status(tickets, 1, "resolved")
    assert get_ticket_status(True) == "Заявка решена"
    assert get_ticket_status(False) == "Заявка не решена"
    with pytest.raises(ValueError):
        cancel_ticket(tickets, 1)


def test_cancellation_keeps_history_and_ids(tickets):
    cancel_ticket(tickets, 1)
    assert len(tickets) == 2
    assert get_ticket(tickets, 1)["status"] == "cancelled"
    assert create_ticket(tickets, "Новая", "Описание неисправности",
                         "hardware", 1, False) == 3


def test_assignment_checks_category_and_existence(tickets, specialists):
    before = deepcopy(tickets)
    for specialist_id in (2, 999):
        with pytest.raises(ValueError):
            assign_ticket(tickets, specialists, 1, specialist_id)
    assert tickets == before
    with pytest.raises(ValueError):
        get_ticket(tickets, 999)


def test_cannot_resolve_unassigned_or_assign_twice(tickets, specialists):
    with pytest.raises(ValueError):
        change_status(tickets, 1, "resolved")
    assign_ticket(tickets, specialists, 1, 1)
    with pytest.raises(ValueError):
        assign_ticket(tickets, specialists, 1, 1)


def test_search_filters_and_sorting(tickets):
    assert [t["id"] for t in find_tickets(tickets, "ПЕЧАТАЕТ")] == [1]
    assert find_tickets(tickets, "несуществующее") == []
    assert [t["id"] for t in filter_tickets(
        tickets, "new", "high", date(2026, 9, 16))] == [2]
    assert filter_tickets(tickets, since=date(2026, 9, 17)) == []
    assert [t["id"] for t in sort_tickets(tickets)] == [2, 1]
    assert [t["id"] for t in tickets] == [1, 2]


def test_statistics_include_empty_statuses(tickets):
    cancel_ticket(tickets, 1)
    assert ticket_statistics(tickets) == {
        "total": 2, "new": 1, "in_progress": 0,
        "resolved": 0, "cancelled": 1,
    }
    assert ticket_statistics([])["total"] == 0
