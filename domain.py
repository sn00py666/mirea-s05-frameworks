"""Сущности журнала технической поддержки."""

from dataclasses import dataclass


@dataclass
class Specialist:
    id: int
    name: str
    categories: list[str]
    max_active: int

    def __str__(self) -> str:
        return f"#{self.id} {self.name}"


@dataclass
class Ticket:
    id: int
    title: str
    description: str
    category: str
    affected_users: int
    work_stopped: bool
    priority: str
    status: str
    assigned_to: int | None
    created_at: str

    def __str__(self) -> str:
        return f"#{self.id} {self.title}"

    def transition(self, status: str) -> None:
        """Применить допустимый переход жизненного цикла."""
        transitions = {
            "new": {"cancelled"},
            "in_progress": {"resolved", "cancelled"},
            "resolved": set(),
            "cancelled": set(),
        }
        if status not in transitions[self.status]:
            raise ValueError("Недопустимый переход статуса")
        self.status = status

    def assign(self, specialist: Specialist, active: int) -> None:
        """Назначить свободного специалиста подходящей категории."""
        if self.status != "new":
            raise ValueError("Назначать можно только новые заявки")
        if active >= specialist.max_active:
            raise ValueError("У специалиста исчерпан лимит активных заявок")
        if self.category not in specialist.categories:
            raise ValueError("Специалист не обслуживает эту категорию")
        self.assigned_to = specialist.id
        self.status = "in_progress"
