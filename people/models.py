from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    code = models.SlugField("Код", primary_key=True)
    name = models.CharField("Название", max_length=100, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "категория"
        verbose_name_plural = "категории"

    def __str__(self):
        return self.name


class Specialist(models.Model):
    name = models.CharField("Имя", max_length=150)
    skills = models.ManyToManyField(
        Category, related_name="specialists", verbose_name="Категории",
    )
    max_active = models.PositiveIntegerField(
        "Лимит активных заявок", validators=[MinValueValidator(1)],
    )

    class Meta:
        ordering = ["name", "id"]
        verbose_name = "специалист"
        verbose_name_plural = "специалисты"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(max_active__gte=1),
                name="specialist_positive_capacity",
            ),
        ]

    @property
    def categories(self):
        return [category.name for category in self.skills.all()]

    def __str__(self):
        return self.name
