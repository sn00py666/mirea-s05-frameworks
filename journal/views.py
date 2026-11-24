from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from .forms import AssignmentForm, TicketFilterForm, TicketForm
from .models import Ticket, priority_order

ORDER_BY = {
    "priority": (priority_order(), "created_at", "pk"),
    "newest": ("-created_at", "-pk"),
    "oldest": ("created_at", "pk"),
}

OPEN_STATES = (Ticket.Status.NEW, Ticket.Status.IN_PROGRESS)


def index(request):
    data = request.GET.copy()
    data.setdefault("sort", "priority")
    form = TicketFilterForm(data)
    tickets = Ticket.objects.with_contacts()
    sort = "priority"
    if form.is_valid():
        values = form.cleaned_data
        category = values["category"]
        tickets = tickets.matching(
            status=values["status"], category=category.pk if category else "",
            active=values["active"], q=values["q"],
        )
        if values["since"]:
            tickets = tickets.filter(created_at__date__gte=values["since"])
        sort = values["sort"] or sort
    else:
        tickets = tickets.none()
    page = Paginator(tickets.order_by(*ORDER_BY[sort]), 5).get_page(
        request.GET.get("page"),
    )
    return render(request, "journal/list.html", {
        "tickets": page.object_list, "page_obj": page, "filter": form,
    })


def ticket_detail(request, ticket, assignment=None):
    if assignment is None and ticket.status == Ticket.Status.NEW:
        assignment = AssignmentForm(ticket=ticket)
    return render(request, "journal/detail.html", {
        "ticket": ticket, "assignment": assignment,
        "editable": ticket.status in OPEN_STATES,
    })


def detail(request, pk):
    return ticket_detail(
        request, get_object_or_404(Ticket.objects.with_contacts(), pk=pk),
    )


def edit_form(request, ticket=None):
    form = TicketForm(
        request.POST if request.method == "POST" else None,
        instance=ticket,
    )
    if request.method == "POST" and form.is_valid():
        return redirect(form.save())
    return render(request, "journal/form.html", {
        "form": form, "ticket": ticket,
    })


@require_http_methods(["GET", "POST"])
@transaction.atomic
def create(request):
    return edit_form(request)


@require_http_methods(["GET", "POST"])
@transaction.atomic
def edit(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk, status__in=OPEN_STATES)
    return edit_form(request, ticket)


@require_POST
@transaction.atomic
def assign(request, pk):
    ticket = get_object_or_404(
        Ticket.objects.with_contacts(), pk=pk, status=Ticket.Status.NEW,
    )
    form = AssignmentForm(request.POST, ticket=ticket)
    if form.is_valid():
        ticket.assigned_to = form.cleaned_data["specialist"]
        ticket.status = Ticket.Status.IN_PROGRESS
        ticket.save(update_fields=["assigned_to", "status"])
        return redirect(ticket)
    return ticket_detail(request, ticket, form)


@require_POST
@transaction.atomic
def cancel(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk, status__in=OPEN_STATES)
    ticket.status = Ticket.Status.CANCELLED
    ticket.save(update_fields=["status"])
    return redirect(ticket)


@require_POST
@transaction.atomic
def resolve(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk, status=Ticket.Status.IN_PROGRESS)
    ticket.status = Ticket.Status.RESOLVED
    ticket.save(update_fields=["status"])
    return redirect(ticket)
