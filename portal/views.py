from django.db.models import Count, Max
from django.shortcuts import render

from journal.models import Ticket


def home(request):
    return render(request, "portal/home.html")


def not_found(request, exception):
    return render(request, "404.html", status=404)


def stats(request):
    grouped = Ticket.objects.values("status").annotate(
        count=Count("id"),
    ).order_by("status")
    counts = {item["status"]: item["count"] for item in grouped}
    totals = Ticket.objects.aggregate(total=Count("id"),
                                      maximum=Max("affected_users"))
    categories = Ticket.objects.values("category__name").annotate(
        count=Count("id"),
    ).order_by("-count", "category__name")
    choices = Ticket._meta.get_field("status").choices
    return render(request, "portal/stats.html", {
        "counts": [(label, counts.get(code, 0))
                   for code, label in choices],
        "categories": categories,
        **totals,
    })
