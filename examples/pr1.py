"""ПР1. Начальный сценарий системы технических заявок."""

from datetime import datetime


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


def main() -> None:
    """Проверить заявку и показать ее регистрационную карточку."""
    title = "Не работает принтер"
    description = "Принтер в учебной аудитории не печатает документы."
    affected_users = int("12")
    work_stopped = False
    is_resolved = False
    created_at = datetime(2026, 9, 15, 10, 0)
    priority = select_priority(affected_users, work_stopped)
    allowed = can_register_ticket(title, description)
    if allowed:
        print("Заявка №1 зарегистрирована")
        print(f"Тема: {title}")
        print(f"Описание: {description}")
        print(f"Затронуто пользователей: {affected_users}")
        print(f"Приоритет: {priority}")
        print(f"Создана: {created_at:%d.%m.%Y %H:%M}")
        print(get_ticket_status(is_resolved))
    else:
        print("Ошибка: тема короче 3 или описание короче 10 символов")


if __name__ == "__main__":
    main()
