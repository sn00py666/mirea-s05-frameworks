from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from people.models import Category

from .models import Ticket, priority_order

SORTS = {
    "priority": ("По приоритету", (priority_order(), "created_at", "pk")),
    "newest": ("Сначала новые", ("-created_at", "-pk")),
    "oldest": ("Сначала ранние", ("created_at", "pk")),
}


def list_context(request, tickets, sort):
    page = Paginator(tickets.order_by(
        *SORTS.get(sort, SORTS["priority"])[1],
    ), per_page=5).get_page(request.GET.get("page"))
    return {
        "tickets": page.object_list,
        "page_obj": page,
        "sorts": [(key, label) for key, (label, _) in SORTS.items()],
        "categories": Category.objects.all(),
        "statuses": Ticket.Status.choices,
    }


def index(request):
    tickets = Ticket.objects.with_contacts().matching(
        status=request.GET.get("status", ""),
        category=request.GET.get("category", ""),
        active=request.GET.get("active") == "1",
        q=request.GET.get("q", ""),
    )
    context = list_context(request, tickets, request.GET.get("sort", ""))
    return render(request, "journal/list.html", context)


def detail(request, pk):
    ticket = get_object_or_404(Ticket.objects.with_contacts(), pk=pk)
    return render(request, "journal/detail.html", {"ticket": ticket})
