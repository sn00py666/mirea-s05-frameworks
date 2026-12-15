from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    display_name = models.CharField("Отображаемое имя", max_length=80)
    email = models.EmailField("Электронная почта", unique=True)

    def __str__(self):
        return self.display_name or self.username

    class Meta(AbstractUser.Meta):
        permissions = [("view_summary", "Смотреть сводку по своим заявкам")]
