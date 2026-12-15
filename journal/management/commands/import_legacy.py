"""Перенос проверенной базы ПР7 в таблицы Django ORM."""

from contextlib import closing
from datetime import datetime
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from db.database import DB_PATH, connect
from db.import_json import import_json
from journal.models import Ticket
from people.models import Category, Specialist


class Command(BaseCommand):
    help = "Переносит учебные категории, специалистов и заявки из базы ПР7."

    def add_arguments(self, parser):
        parser.add_argument("--source", type=Path, default=DB_PATH)

    @transaction.atomic
    def handle(self, *args, source, **options):
        if source == DB_PATH and not source.exists():
            import_json(source.parent, source)
        if not source.is_file():
            raise CommandError(f"База ПР7 не найдена: {source}")
        if Ticket.objects.exists() or Specialist.objects.exists():
            raise CommandError("Для импорта нужна пустая база заявок.")
        with closing(connect(source)) as legacy:
            if legacy.execute("PRAGMA foreign_key_check").fetchone():
                raise CommandError("Нарушены внешние ключи базы ПР7.")
            for row in legacy.execute("SELECT * FROM categories"):
                Category.objects.update_or_create(
                    code=row["code"], defaults={"name": row["name"]},
                )
            skills = {}
            for row in legacy.execute("SELECT * FROM specialist_categories"):
                skills.setdefault(row["specialist_id"], []).append(
                    row["category_code"],
                )
            for row in legacy.execute("SELECT * FROM specialists"):
                specialist = Specialist.objects.create(**dict(row))
                specialist.skills.set(skills.get(specialist.pk, []))
            owner = User.objects.create_user(
                username="legacy", email="legacy@example.invalid",
                display_name="Учебный архив",
            )
            for row in legacy.execute("SELECT * FROM tickets"):
                fields = dict(row)
                fields["created_at"] = timezone.make_aware(
                    datetime.fromisoformat(fields["created_at"]),
                )
                fields["category_id"] = fields.pop("category")
                fields["assigned_to_id"] = fields.pop("assigned_to")
                Ticket.objects.create(owner=owner, **fields)
        self.stdout.write(self.style.SUCCESS(
            f"Перенесено: {Ticket.objects.count()} заявок, "
            f"{Specialist.objects.count()} специалистов.",
        ))
