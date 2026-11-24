from django import forms
from django.contrib import admin

from journal.models import Ticket

from .models import Category, Specialist


class WorkInline(admin.TabularInline):
    model = Ticket
    fields = ("title", "priority", "status", "created_at")
    readonly_fields = fields
    show_change_link = True
    can_delete = False
    extra = 0

    def has_add_permission(self, request, obj=None):
        return False


class SpecialistAdminForm(forms.ModelForm):
    def clean(self):
        values = super().clean()
        if self.instance.pk:
            tickets = self.instance.tickets.all()
            skills = values.get("skills")
            if skills is not None and tickets.exclude(
                    category_id__in=skills.values_list("pk", flat=True),
            ).exists():
                self.add_error("skills", "Эта категория есть в заявках.")
            limit = values.get("max_active")
            if limit is not None and tickets.filter(
                    status=Ticket.Status.IN_PROGRESS).count() > limit:
                self.add_error("max_active", "Лимит меньше текущей нагрузки.")
        return values


@admin.register(Specialist)
class SpecialistAdmin(admin.ModelAdmin):
    form = SpecialistAdminForm
    list_display = ("name", "slug", "max_active", "categories_list")
    list_filter = ("skills",)
    search_fields = ("name", "slug")
    ordering = ("name", "pk")
    filter_horizontal = ("skills",)
    inlines = (WorkInline,)

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("skills")

    @admin.display(description="Категории")
    def categories_list(self, specialist):
        return ", ".join(specialist.categories)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("code", "name")
    search_fields = ("code", "name")
    ordering = ("name",)

    def get_readonly_fields(self, request, obj=None):
        return ("code",) if obj else ()
