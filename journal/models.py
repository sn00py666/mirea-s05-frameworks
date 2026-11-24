from django.core.validators import MinLengthValidator
from django.db import models
from django.db.models import Case, IntegerField, Q, Value, When
from django.urls import reverse
from django.utils import timezone

from tickets import select_priority


class Ticket(models.Model):
    title = models.CharField(
        "Тема", max_length=200, validators=[MinLengthValidator(3)],
    )
    description = models.TextField(
        "Описание", validators=[MinLengthValidator(10)],
    )
    category = models.ForeignKey(
        "people.Category", on_delete=models.PROTECT, related_name="tickets",
        verbose_name="Категория",
    )
    affected_users = models.PositiveIntegerField(
        "Затронуто пользователей", default=0,
    )
    work_stopped = models.BooleanField("Работа остановлена", default=False)
    priority = models.CharField("Приоритет", max_length=6, choices=[
        ("high", "Высокий"), ("medium", "Средний"), ("low", "Низкий"),
    ], default="low")
    status = models.CharField("Статус", max_length=11, choices=[
        ("new", "Новая"), ("in_progress", "В работе"),
        ("resolved", "Решена"), ("cancelled", "Отменена"),
    ], default="new")
    assigned_to = models.ForeignKey(
        "people.Specialist", null=True, blank=True, on_delete=models.PROTECT,
        related_name="tickets", verbose_name="Исполнитель",
    )
    created_at = models.DateTimeField("Создана", default=timezone.now)

    class Meta:
        verbose_name = "заявка"
        verbose_name_plural = "заявки"
        ordering = ["-created_at", "-id"]
        indexes = [
            models.Index(fields=["status", "priority"]),
            models.Index(fields=["assigned_to", "status"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=~Q(status="new") | Q(assigned_to__isnull=True),
                name="new_ticket_unassigned",
            ),
            models.CheckConstraint(
                condition=(~Q(status__in=["in_progress", "resolved"])
                           | Q(assigned_to__isnull=False)),
                name="assigned_status_requires_specialist",
            ),
        ]

    def __str__(self):
        return f"№{self.pk} {self.title}"

    def get_absolute_url(self):
        return reverse("journal:detail", args=[self.pk])

    def save(self, *args, **kwargs):
        self.priority = select_priority(self.affected_users, self.work_stopped)
        if kwargs.get("update_fields") is not None:
            fields = set(kwargs["update_fields"])
            if fields & {"affected_users", "work_stopped"}:
                kwargs["update_fields"] = fields | {"priority"}
        super().save(*args, **kwargs)


def priority_order():
    return Case(
        When(priority="high", then=Value(0)),
        When(priority="medium", then=Value(1)),
        default=Value(2), output_field=IntegerField(),
    )
