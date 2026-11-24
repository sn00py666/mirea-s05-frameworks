"""Загрузка, проверка и атомарное сохранение JSON в UTF-8."""

import json
from dataclasses import asdict
import os
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

from domain import Specialist, Ticket
from tickets import can_register_ticket, select_priority
from utils import CATEGORIES, STATUSES, require_int


def load_json(filename: str | Path) -> list[dict]:
    """Прочитать список записей; отсутствующий файл означает пустой каталог."""
    try:
        with open(filename, encoding="utf-8") as stream:
            data = json.load(stream)
    except FileNotFoundError:
        return []
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        message = f"Файл {Path(filename).name}: поврежден JSON"
        raise ValueError(message) from error
    if (not isinstance(data, list)
            or any(type(item) is not dict for item in data)):
        raise ValueError("JSON должен содержать список словарей")
    seen = set()
    for item in data:
        item_id = require_int(item.get("id"), "Идентификатор")
        if item_id in seen:
            raise ValueError("Повторяющийся идентификатор в JSON")
        seen.add(item_id)
    return data


def save_json(filename: str | Path, data: list[dict]) -> None:
    """Записать временный файл и заменить исходный только после успеха."""
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent,
            suffix=".tmp", delete=False,
        ) as stream:
            temporary = Path(stream.name)
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def load_specialists(filename: str | Path) -> dict[int, Specialist]:
    """Восстановить словарь специалистов и проверить поля записей."""
    result = {}
    for item in load_json(filename):
        if not isinstance(item.get("name"), str) or not item["name"].strip():
            raise ValueError("Некорректное имя специалиста")
        categories = item.get("categories")
        if (not isinstance(categories, list) or not categories
                or any(cat not in CATEGORIES for cat in categories)):
            raise ValueError("Некорректные категории специалиста")
        require_int(item.get("max_active", ""), "Лимит активных заявок")
        item_id = item["id"]
        result[item_id] = Specialist(
            item_id, item["name"], categories, item["max_active"],
        )
    return result


def save_specialists(
    filename: str | Path, specialists: dict[int, Specialist],
) -> None:
    """Сохранить значения словаря специалистов в JSON-массив."""
    save_json(filename, [asdict(item) for item in specialists.values()])


def load_tickets(filename: str | Path) -> list[Ticket]:
    """Загрузить заявки и проверить типы, даты и согласованность полей."""
    result = []
    for item in load_json(filename):
        title, description = item.get("title"), item.get("description")
        if (not isinstance(title, str) or not isinstance(description, str)
                or not can_register_ticket(title, description)):
            raise ValueError("Некорректная тема или описание заявки")
        if item.get("category") not in CATEGORIES:
            raise ValueError("Неизвестная категория заявки")
        if item.get("status") not in STATUSES:
            raise ValueError("Неизвестный статус заявки")
        users = require_int(item.get("affected_users", ""), "Пользователи", 0)
        if type(item.get("work_stopped")) is not bool:
            raise ValueError("Некорректный признак остановки работы")
        priority = select_priority(users, item["work_stopped"])
        if item.get("priority") != priority:
            raise ValueError("Приоритет не соответствует влиянию проблемы")
        try:
            parsed = datetime.fromisoformat(item["created_at"])
            if parsed.isoformat(timespec="seconds") != item["created_at"]:
                raise ValueError
            if parsed.tzinfo is not None:
                raise ValueError
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError("Некорректная дата создания заявки") from error
        if "assigned_to" not in item:
            raise ValueError("Отсутствует поле исполнителя")
        assigned = item["assigned_to"]
        if assigned is not None:
            require_int(assigned, "Идентификатор исполнителя")
        if item["status"] == "new" and assigned is not None:
            raise ValueError("У новой заявки не должно быть исполнителя")
        if item["status"] in ("in_progress", "resolved") and assigned is None:
            raise ValueError("Для этого статуса необходим исполнитель")
        result.append(Ticket(
            item["id"], title, description, item["category"], users,
            item["work_stopped"], priority, item["status"], assigned,
            item["created_at"],
        ))
    return result


def save_tickets(filename: str | Path, tickets: list[Ticket]) -> None:
    """Сохранить журнал заявок."""
    save_json(filename, [asdict(item) for item in tickets])


def validate_links(
    tickets: list[Ticket], specialists: dict[int, Specialist],
) -> None:
    """Проверить исполнителей, их категории и предел активной нагрузки."""
    counts = {key: 0 for key in specialists}
    for item in tickets:
        assigned = item.assigned_to
        if assigned is None:
            continue
        if assigned not in specialists:
            raise ValueError("Заявка ссылается на отсутствующего специалиста")
        if item.category not in specialists[assigned].categories:
            raise ValueError("Категория заявки не соответствует исполнителю")
        if item.status == "in_progress":
            counts[assigned] += 1
    if any(counts[key] > item.max_active
           for key, item in specialists.items()):
        raise ValueError("В файлах превышен лимит нагрузки специалиста")
