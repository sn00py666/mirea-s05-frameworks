from django.conf import settings
from django.core.validators import MinLengthValidator
from django.db import models
from django.db.models import Case, IntegerField, Q, Value, When
from django.urls import reverse
from django.utils import timezone

from tickets import select_priority

from .querysets import TicketQuerySet


class Ticket(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Новая"
        IN_PROGRESS = "in_progress", "В работе"
        RESOLVED = "resolved", "Решена"
        CANCELLED = "cancelled", "Отменена"

    class Priority(models.TextChoices):
        HIGH = "high", "Высокий"
        MEDIUM = "medium", "Средний"
        LOW = "low", "Низкий"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
        related_name="requests", verbose_name="Владелец",
    )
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
    priority = models.CharField(
        "Приоритет", max_length=6, choices=Priority.choices,
        default=Priority.LOW,
    )
    status = models.CharField(
        "Статус", max_length=11, choices=Status.choices, default=Status.NEW,
    )
    assigned_to = models.ForeignKey(
        "people.Specialist", null=True, blank=True, on_delete=models.PROTECT,
        related_name="tickets", verbose_name="Исполнитель",
    )
    created_at = models.DateTimeField("Создана", default=timezone.now)

    objects = TicketQuerySet.as_manager()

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
        fields = kwargs.get("update_fields")
        if fields is None:
            self.priority = select_priority(
                self.affected_users, self.work_stopped,
            )
        else:
            fields = set(fields)
            inputs = {"affected_users", "work_stopped"}
            if fields & (inputs | {"priority"}):
                # Значения вне update_fields остаются прежними в базе.
                values = {key: getattr(self, key) for key in inputs & fields}
                missing = inputs - fields
                if missing:
                    old = Ticket.objects.values(*missing).get(pk=self.pk)
                    values.update(old)
                self.priority = select_priority(**values)
                fields.add("priority")
            kwargs["update_fields"] = fields
        super().save(*args, **kwargs)


def priority_order():
    return Case(
        When(priority="high", then=Value(0)),
        When(priority="medium", then=Value(1)),
        default=Value(2), output_field=IntegerField(),
    )
