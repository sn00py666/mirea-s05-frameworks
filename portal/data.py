"""Параметризованные выборки SQLite для страниц ПР7."""

from datetime import datetime

from db.database import read
from db.import_json import CATEGORIES
from utils import STATUSES

STATUS_LABELS = dict(zip(STATUSES, [
    "Новая", "В работе", "Решена", "Отменена",
]))
PRIORITY_LABELS = {"high": "Высокий", "medium": "Средний", "low": "Низкий"}

TICKET_SELECT = """
    SELECT t.*, s.name AS specialist FROM tickets AS t
    LEFT JOIN specialists AS s ON s.id = t.assigned_to
"""
SPECIALIST_SELECT = """
    SELECT s.*, COUNT(t.id) AS active,
           (SELECT group_concat(category_code)
            FROM specialist_categories WHERE specialist_id = s.id) AS codes
    FROM specialists AS s
    LEFT JOIN tickets AS t ON t.assigned_to = s.id AND t.status = 'in_progress'
"""


def present_ticket(row):
    result = dict(row)
    result["created_at"] = datetime.fromisoformat(row["created_at"])
    result["get_status_display"] = STATUS_LABELS[row["status"]]
    result["get_priority_display"] = PRIORITY_LABELS[row["priority"]]
    result["get_category_display"] = CATEGORIES[row["category"]]
    result["assigned_to"] = row["specialist"]
    return result


def ticket_list():
    rows = read(TICKET_SELECT + """
        ORDER BY CASE t.priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1
            ELSE 2 END, t.created_at, t.id
    """)
    return [present_ticket(row) for row in rows]


def get_ticket(pk):
    rows = read(TICKET_SELECT + " WHERE t.id = ?", (pk,))
    return present_ticket(rows[0]) if rows else None


def present_specialist(row):
    result = dict(row)
    result["categories"] = [CATEGORIES[c] for c in row["codes"].split(",")]
    return result


def specialist_list(category="", available=False):
    rows = read(SPECIALIST_SELECT + """
        WHERE (? = '' OR EXISTS (SELECT 1 FROM specialist_categories
            WHERE specialist_id = s.id AND category_code = ?))
        GROUP BY s.id HAVING (? = 0 OR COUNT(t.id) < s.max_active)
        ORDER BY casefold(s.name), s.id
    """, (category, category, int(available)))
    return [present_specialist(row) for row in rows]


def get_specialist(pk):
    rows = read(SPECIALIST_SELECT + " WHERE s.id = ? GROUP BY s.id", (pk,))
    return present_specialist(rows[0]) if rows else None


def statistics():
    rows = read(
        "SELECT status, COUNT(*) AS total FROM tickets GROUP BY status")
    counts = {r["status"]: r["total"] for r in rows}
    return [(label, counts.get(code, 0))
            for code, label in STATUS_LABELS.items()]
