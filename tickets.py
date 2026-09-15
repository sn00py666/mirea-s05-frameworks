"""Функции регистрации, поиска и обработки технических заявок."""

from datetime import date, datetime

from specialists import check_specialist_capacity
from utils import CATEGORIES, PRIORITIES, STATUSES, require_int


def can_register_ticket(title: str, description: str) -> bool:
    """Проверить минимальную длину темы и описания заявки."""
    return len(title.strip()) >= 3 and len(description.strip()) >= 10


def select_priority(affected_users: int, work_stopped: bool) -> str:
    """Определить приоритет по числу пользователей и остановке работы."""
    if work_stopped or affected_users >= 20:
        return "high"
    elif affected_users >= 5:
        return "medium"
    return "low"


def get_ticket_status(is_resolved: bool) -> str:
    """Вернуть текст о результате решения технической заявки."""
    if is_resolved:
        return "Заявка решена"
    return "Заявка не решена"


def create_ticket(
    tickets: list[dict], title: str, description: str, category: str,
    affected_users: int, work_stopped: bool, *,
    created_at: datetime | None = None,
) -> int:
    """Создать новую заявку; вернуть ID. Входные данные проверяются."""
    if not isinstance(title, str) or not isinstance(description, str):
        raise ValueError("Тема и описание должны быть строками")
    if not can_register_ticket(title, description):
        raise ValueError("Тема: от 3 символов; описание: от 10 символов")
    if category not in CATEGORIES:
        raise ValueError("Неизвестная категория")
    require_int(affected_users, "Количество пользователей", minimum=0)
    if type(work_stopped) is not bool:
        raise ValueError("Признак остановки работы должен быть bool")
    ticket_id = max((item["id"] for item in tickets), default=0) + 1
    tickets.append({
        "id": ticket_id, "title": title.strip(),
        "description": description.strip(), "category": category,
        "affected_users": affected_users, "work_stopped": work_stopped,
        "priority": select_priority(affected_users, work_stopped),
        "status": "new", "assigned_to": None,
        "created_at": (created_at or datetime.now()).isoformat(
            timespec="seconds"),
    })
    return ticket_id


def get_ticket(tickets: list[dict], ticket_id: int) -> dict:
    """Найти заявку по ID либо сообщить об отсутствии."""
    for item in tickets:
        if item["id"] == ticket_id:
            return item
    raise ValueError("Заявка не найдена")


def find_tickets(tickets: list[dict], query: str) -> list[dict]:
    """Поиск подстроки в теме и описании без учета регистра."""
    query = query.strip().casefold()
    return [item for item in tickets
            if query in (item["title"] + " " + item["description"]).casefold()]


def filter_tickets(
    tickets: list[dict], status: str | None = None,
    priority: str | None = None, since: date | None = None,
) -> list[dict]:
    """Отобрать заявки по статусу, приоритету и нижней границе даты."""
    if status is not None and status not in STATUSES:
        raise ValueError("Неизвестный статус")
    if priority is not None and priority not in PRIORITIES:
        raise ValueError("Неизвестный приоритет")
    result = []
    for item in tickets:
        if status is not None and item["status"] != status:
            continue
        if priority is not None and item["priority"] != priority:
            continue
        if since and datetime.fromisoformat(item["created_at"]).date() < since:
            continue
        result.append(item)
    return result


def sort_tickets(tickets: list[dict]) -> list[dict]:
    """Сначала срочные, затем более старые заявки; ID разрешает равенство."""
    return sorted(tickets, key=lambda item: (
        PRIORITIES[item["priority"]], item["created_at"], item["id"]))


def assign_ticket(
    tickets: list[dict], specialists: dict[int, dict],
    ticket_id: int, specialist_id: int,
) -> None:
    """Назначить новую заявку подходящему свободному специалисту."""
    item = get_ticket(tickets, ticket_id)
    if item["status"] != "new":
        raise ValueError("Назначать можно только новые заявки")
    if not check_specialist_capacity(specialists, tickets, specialist_id):
        raise ValueError("У специалиста исчерпан лимит активных заявок")
    if item["category"] not in specialists[specialist_id]["categories"]:
        raise ValueError("Специалист не обслуживает эту категорию")
    item["assigned_to"] = specialist_id
    item["status"] = "in_progress"


def change_status(tickets: list[dict], ticket_id: int, status: str) -> None:
    """Завершить или отменить заявку согласно допустимым переходам."""
    item = get_ticket(tickets, ticket_id)
    transitions = {
        "new": {"cancelled"},
        "in_progress": {"resolved", "cancelled"},
        "resolved": set(), "cancelled": set(),
    }
    if status not in transitions[item["status"]]:
        raise ValueError("Недопустимый переход статуса")
    item["status"] = status


def cancel_ticket(tickets: list[dict], ticket_id: int) -> None:
    """Отменить заявку, сохранив ее в журнале."""
    change_status(tickets, ticket_id, "cancelled")


def ticket_statistics(tickets: list[dict]) -> dict[str, int]:
    """Получить количество заявок всего и по каждому статусу."""
    result = {status: 0 for status in STATUSES}
    for item in tickets:
        result[item["status"]] += 1
    result["total"] = len(tickets)
    return result
