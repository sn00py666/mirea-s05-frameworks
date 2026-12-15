from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError

from accounts.models import User


class Command(BaseCommand):
    help = "Назначает пользователю группу со сводкой заявок."

    def add_arguments(self, parser):
        parser.add_argument("username")

    def handle(self, username, **options):
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise CommandError("Пользователь не найден")
        group, _ = Group.objects.get_or_create(name="Заявители")
        group.permissions.add(Permission.objects.get(
            content_type__app_label="accounts", codename="view_summary",
        ))
        user.groups.add(group)
        self.stdout.write(f"{username}: {group.name}, право view_summary")
