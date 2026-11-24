from django.contrib import admin
from django.db.models import Q

from .models import Ticket


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "category", "status", "priority",
                    "assigned_to", "created_at")
    list_filter = ("status", "priority", "category")
    list_select_related = ("category", "assigned_to")
    search_fields = ("title", "description", "assigned_to__name")
    ordering = ("-created_at", "-pk")
    list_per_page = 10
    readonly_fields = ("status", "priority", "assigned_to", "created_at")

    def get_readonly_fields(self, request, obj=None):
        if obj and obj.assigned_to_id:
            return (*self.readonly_fields, "category")
        return self.readonly_fields

    def get_search_results(self, request, queryset, search_term):
        term = search_term.strip().casefold()
        if not term:
            return queryset, False
        return queryset.filter(
            Q(title__casefold__contains=term)
            | Q(description__casefold__contains=term)
            | Q(assigned_to__name__casefold__contains=term),
        ), False
