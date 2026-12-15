from django.db.models import Count, Max
from django.shortcuts import render

from django.views.generic import TemplateView

from journal.models import Ticket
from .mixins import DataMixin


class HomeView(DataMixin, TemplateView):
    template_name = "portal/home.html"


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
    show_large_groups = request.GET.get("min_count") == "4"
    if show_large_groups:
        categories = categories.filter(count__gte=4)
    choices = Ticket.Status.choices
    return render(request, "portal/stats.html", {
        "counts": [(label, counts.get(code, 0))
                   for code, label in choices],
        "categories": categories,
        "show_large_groups": show_large_groups,
        **totals,
    })
