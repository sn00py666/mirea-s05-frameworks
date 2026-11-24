"""Консольный интерфейс системы технических заявок."""

import argparse
from copy import deepcopy
from datetime import datetime
from pathlib import Path

from domain import Specialist, Ticket
from specialists import (
    active_count, add_specialist, available_specialists, find_specialist,
    sort_specialists,
)
from storage import (
    load_specialists, load_tickets, save_specialists, save_tickets,
    validate_links,
)
from tickets import (
    assign_ticket, cancel_ticket, change_status, create_ticket, filter_tickets,
    find_tickets, get_ticket_status, sort_tickets, ticket_statistics,
)
from utils import CATEGORIES, PRIORITIES, STATUSES, input_choice, input_date
from utils import input_int

MENU = """
=== Система технических заявок ===
1. Показать заявки
2. Создать заявку
3. Найти заявку по теме или описанию
4. Отобрать заявки по статусу и приоритету
5. Показать специалистов и нагрузку
6. Добавить специалиста
7. Найти доступных специалистов по категории
8. Назначить заявку специалисту
9. Отметить заявку решенной
10. Отменить заявку
11. Статистика
12. Заявки начиная с даты
13. Найти специалиста по имени
0. Выход
"""


def show_tickets(tickets: list[Ticket]) -> None:
    """Вывести заявки в порядке приоритета и времени создания."""
    if not tickets:
        print("Заявок нет")
    for item in sort_tickets(tickets):
        print(f"#{item.id} | {item.priority} | {item.status} | "
              f"{item.title}")
        print(f"  {item.category} | {item.created_at} | "
              f"Исполнитель: {item.assigned_to or '-'}")
        print(f"  {item.description}")
        print("  " + get_ticket_status(item.status == "resolved"))


def show_specialists(
    specialists: dict[int, Specialist], tickets: list[Ticket],
) -> None:
    """Вывести каталог и активную нагрузку каждого специалиста."""
    if not specialists:
        print("Специалистов нет")
    for item in sort_specialists(specialists):
        count = active_count(tickets, item.id)
        print(f"#{item.id} | {item.name} | "
              f"{', '.join(item.categories)} | "
              f"Нагрузка: {count}/{item.max_active}")


def edit_tickets(
    choice: str, tickets: list[Ticket], specialists: dict[int, Specialist],
) -> str:
    """Выполнить выбранное изменение в рабочей копии журнала."""
    if choice == "2":
        title = input("Тема: ")
        description = input("Описание: ")
        category = input_choice("Категория (hardware/software/network): ",
                                CATEGORIES)
        users = input_int("Затронуто пользователей: ", minimum=0)
        stopped = input_choice("Работа остановлена (да/нет): ", ("да", "нет"))
        ticket_id = create_ticket(tickets, title, description, category,
                                  users, stopped == "да")
        return f"Заявка #{ticket_id} зарегистрирована"
    ticket_id = input_int("ID заявки: ")
    if choice == "8":
        specialist_id = input_int("ID специалиста: ")
        assign_ticket(tickets, specialists, ticket_id, specialist_id)
        return "Исполнитель назначен, заявка в работе"
    if choice == "9":
        change_status(tickets, ticket_id, "resolved")
        return get_ticket_status(True)
    cancel_ticket(tickets, ticket_id)
    return "Заявка отменена"


def view_data(
    choice: str, tickets: list[Ticket], specialists: dict[int, Specialist],
) -> None:
    """Обработать пункты меню, которые только читают данные."""
    if choice == "1":
        show_tickets(tickets)
    elif choice == "3":
        show_tickets(find_tickets(tickets, input("Поиск: ")))
    elif choice == "4":
        status = input_choice("Статус (или all): ", (*STATUSES, "all"))
        priority = input_choice("Приоритет (или all): ", (*PRIORITIES, "all"))
        show_tickets(filter_tickets(
            tickets, None if status == "all" else status,
            None if priority == "all" else priority,
        ))
    elif choice == "5":
        show_specialists(specialists, tickets)
    elif choice == "7":
        category = input_choice("Категория: ", CATEGORIES)
        found = available_specialists(specialists, tickets, category)
        show_specialists({item.id: item for item in found}, tickets)
    elif choice == "11":
        for name, count in ticket_statistics(tickets).items():
            print(f"{name}: {count}")
    elif choice == "12":
        since = input_date("Начиная с даты (ГГГГ-ММ-ДД): ")
        show_tickets(filter_tickets(tickets, since=since))
    elif choice == "13":
        found = find_specialist(specialists, input("Имя: "))
        show_specialists({item.id: item for item in found}, tickets)
    else:
        print("Неизвестный пункт меню")


def run_menu(data_dir: Path) -> int:
    """Загрузить данные и выполнять меню до выхода или конца ввода."""
    ticket_file = data_dir / "tickets.json"
    specialist_file = data_dir / "specialists.json"
    try:
        tickets = load_tickets(ticket_file)
        specialists = load_specialists(specialist_file)
        validate_links(tickets, specialists)
    except (OSError, ValueError) as error:
        print(f"Ошибка загрузки: {error}.")
        print("Исправьте файлы и повторите запуск.")
        return 1
    try:
        while True:
            print(MENU)
            choice = input("Выберите действие: ").strip()
            if choice == "0":
                print("Работа завершена")
                break
            try:
                if choice in ("2", "8", "9", "10"):
                    updated = deepcopy(tickets)
                    message = edit_tickets(choice, updated, specialists)
                    save_tickets(ticket_file, updated)
                    tickets = updated
                    print(message)
                elif choice == "6":
                    updated_specialists = deepcopy(specialists)
                    name = input("Имя специалиста: ")
                    categories = input("Категории через запятую: ")
                    limit = input_int("Лимит активных заявок: ")
                    specialist_id = add_specialist(
                        updated_specialists, name,
                        [item.strip().lower()
                         for item in categories.split(",")],
                        limit,
                    )
                    save_specialists(specialist_file, updated_specialists)
                    specialists = updated_specialists
                    print(f"Специалист #{specialist_id} добавлен")
                else:
                    view_data(choice, tickets, specialists)
            except (ValueError, OSError) as error:
                print(f"Ошибка: {error}. Изменение не сохранено.")
    except (EOFError, KeyboardInterrupt):
        print("\nВвод завершен. Ранее сохраненные изменения доступны.")
    return 0


def demo() -> None:
    """Повторить сценарий ПР1 на коллекциях; не изменять файлы данных."""
    tickets = []
    create_ticket(
        tickets, "Не работает принтер",
        "Принтер в учебной аудитории не печатает документы.",
        "hardware", 12, False, created_at=datetime(2026, 9, 15, 10, 0),
    )
    show_tickets(tickets)


def main() -> int:
    """Разобрать аргументы командной строки и запустить приложение."""
    parser = argparse.ArgumentParser(description="Система технических заявок")
    parser.add_argument("--demo", action="store_true", help="Сценарий ПР1")
    parser.add_argument("--data-dir", type=Path,
                        default=Path(__file__).resolve().parent / "data")
    args = parser.parse_args()
    if args.demo:
        demo()
        return 0
    return run_menu(args.data_dir)


if __name__ == "__main__":
    raise SystemExit(main())
