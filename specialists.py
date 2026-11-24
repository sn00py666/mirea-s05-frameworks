"""Каталог специалистов и проверка нагрузки."""

from collections.abc import Iterator

from domain import Specialist, Ticket
from utils import CATEGORIES, require_int


def add_specialist(
    specialists: dict[int, Specialist], name: str,
    categories: list[str], max_active: int,
) -> int:
    """Добавить специалиста и вернуть его идентификатор."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Имя специалиста не может быть пустым")
    if not categories or any(item not in CATEGORIES for item in categories):
        raise ValueError("Укажите хотя бы одну допустимую категорию")
    require_int(max_active, "Лимит активных заявок")
    specialist_id = max(specialists, default=0) + 1
    specialists[specialist_id] = Specialist(
        specialist_id, name.strip(), sorted(set(categories)), max_active,
    )
    return specialist_id


def find_specialist(
    specialists: dict[int, Specialist], query: str,
) -> list[Specialist]:
    """Найти специалистов по части имени без учета регистра."""
    return [item for item in specialists.values()
            if query.strip().casefold() in item.name.casefold()]


def active_count(tickets: list[Ticket], specialist_id: int) -> int:
    """Посчитать заявки специалиста, находящиеся в работе."""
    return sum(item.assigned_to == specialist_id
               and item.status == "in_progress" for item in tickets)


def check_specialist_capacity(
    specialists: dict[int, Specialist], tickets: list[Ticket],
    specialist_id: int,
) -> bool:
    """Проверить, что у существующего специалиста есть свободный слот."""
    if specialist_id not in specialists:
        raise ValueError("Специалист не найден")
    return (active_count(tickets, specialist_id)
            < specialists[specialist_id].max_active)


def available_specialists(
    specialists: dict[int, Specialist], tickets: list[Ticket], category: str,
) -> Iterator[Specialist]:
    """Генератор специалистов нужной категории со свободной нагрузкой."""
    if category not in CATEGORIES:
        raise ValueError("Неизвестная категория")
    for item in specialists.values():
        if (category in item.categories and check_specialist_capacity(
                specialists, tickets, item.id)):
            yield item


def sort_specialists(specialists: dict[int, Specialist]) -> list[Specialist]:
    """Вернуть специалистов в алфавитном порядке."""
    return sorted(specialists.values(),
                  key=lambda item: item.name.casefold())
