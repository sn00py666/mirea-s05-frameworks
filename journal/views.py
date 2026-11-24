from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from people.models import Category

from .models import Ticket, priority_order

STATUS_CHOICES = Ticket._meta.get_field("status").choices


def index(request):
    tickets = Ticket.objects.select_related("category", "assigned_to")
    status = request.GET.get("status")
    category = request.GET.get("category")
    search = request.GET.get("q", "").strip().casefold()
    if status and status not in dict(STATUS_CHOICES):
        tickets = tickets.none()
    elif status and category:
        tickets = tickets.filter(status=status, category__code=category)
    elif status:
        tickets = tickets.filter(status=status)
    elif category:
        tickets = tickets.filter(category__code=category)
    if len(search) > 150:
        tickets = tickets.none()
        search = ""
    if request.GET.get("active") == "1":
        tickets = tickets.exclude(status__in=["resolved", "cancelled"])
    if search:
        tickets = tickets.filter(
            Q(title__casefold__contains=search)
            | Q(description__casefold__contains=search),
        )
    page = Paginator(tickets.order_by(
        priority_order(), "created_at", "pk",
    ), per_page=5).get_page(request.GET.get("page"))
    return render(request, "journal/list.html", {
        "tickets": page.object_list,
        "page_obj": page,
        "categories": Category.objects.all(), "statuses": STATUS_CHOICES,
    })


def detail(request, pk):
    ticket = get_object_or_404(
        Ticket.objects.select_related("category", "assigned_to"), pk=pk,
    )
    return render(request, "journal/detail.html", {"ticket": ticket})
