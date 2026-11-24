from django.db import models
from django.db.models import Q


class TicketQuerySet(models.QuerySet):
    def with_contacts(self):
        return self.select_related("category", "assigned_to")

    def open(self):
        return self.exclude(status__in=["resolved", "cancelled"])

    def search(self, text):
        text = text.strip().casefold()
        if not text:
            return self
        return self.filter(
            Q(title__casefold__contains=text)
            | Q(description__casefold__contains=text),
        )

    def matching(self, *, status="", category="", active=False, q=""):
        tickets = self.search(q)
        if status:
            tickets = tickets.filter(status=status)
        if category:
            tickets = tickets.filter(category_id=category)
        if active:
            tickets = tickets.open()
        return tickets
