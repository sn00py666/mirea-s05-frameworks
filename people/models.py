from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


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
    slug = models.SlugField("Адрес", max_length=180, unique=True,
                            blank=True, allow_unicode=True)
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

    def get_absolute_url(self):
        return reverse("people:detail-slug", args=[self.slug])

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name, allow_unicode=True) or "specialist"
            self.slug = base
            number = 2
            while type(self).objects.filter(slug=self.slug).exists():
                self.slug = f"{base}-{number}"
                number += 1
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
