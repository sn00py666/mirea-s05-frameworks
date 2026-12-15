from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from portal.mixins import DataMixin

from .forms import AssignmentForm, TicketFilterForm, TicketForm
from .models import Ticket, priority_order

ORDER_BY = {
    "priority": (priority_order(), "created_at", "pk"),
    "newest": ("-created_at", "-pk"),
    "oldest": ("created_at", "pk"),
}

OPEN_STATES = (Ticket.Status.NEW, Ticket.Status.IN_PROGRESS)


class OwnerMixin(LoginRequiredMixin, DataMixin):
    def get_queryset(self):
        return super().get_queryset().filter(owner=self.request.user)


class TicketList(OwnerMixin, ListView):
    title = "Журнал заявок"
    template_name = "journal/list.html"
    context_object_name = "tickets"
    model = Ticket

    def get_queryset(self):
        data = self.request.GET.copy()
        data.setdefault("sort", "priority")
        self.filters = TicketFilterForm(data)
        tickets = super().get_queryset().with_contacts()
        if not self.filters.is_valid():
            return tickets.none()
        values = self.filters.cleaned_data
        category = values["category"]
        tickets = tickets.matching(
            status=values["status"], category=category.pk if category else "",
            active=values["active"], q=values["q"],
        )
        if values["since"]:
            tickets = tickets.filter(created_at__date__gte=values["since"])
        return tickets.order_by(*ORDER_BY[values["sort"] or "priority"])

    def get_context_data(self, **kwargs):
        return super().get_context_data(filter=self.filters, **kwargs)


class TicketDetail(OwnerMixin, DetailView):
    title = "Карточка заявки"
    model = Ticket
    template_name = "journal/detail.html"

    def get_queryset(self):
        return super().get_queryset().with_contacts()

    def get_context_data(self, **kwargs):
        ticket = self.object
        if ticket.status == Ticket.Status.NEW:
            kwargs.setdefault("assignment", AssignmentForm(ticket=ticket))
        return super().get_context_data(
            editable=ticket.status in OPEN_STATES, **kwargs,
        )


class TicketEditor(OwnerMixin):
    model = Ticket
    template_name = "journal/form.html"
    form_class = TicketForm

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class TicketCreate(TicketEditor, CreateView):
    title = "Новая заявка"

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class TicketUpdate(TicketEditor, UpdateView):
    title = "Редактирование заявки"

    def get_queryset(self):
        return super().get_queryset().filter(status__in=OPEN_STATES)


@login_required
@require_POST
@transaction.atomic
def assign(request, pk):
    ticket = get_object_or_404(
        request.user.requests.with_contacts(), pk=pk,
        status=Ticket.Status.NEW,
    )
    form = AssignmentForm(request.POST, ticket=ticket)
    if form.is_valid():
        ticket.assigned_to = form.cleaned_data["specialist"]
        ticket.status = Ticket.Status.IN_PROGRESS
        ticket.save(update_fields=["assigned_to", "status"])
        return redirect(ticket)
    return render(request, "journal/detail.html", {
        "ticket": ticket, "assignment": form, "editable": True,
        "title": TicketDetail.title,
    })


@login_required
@require_POST
@transaction.atomic
def cancel(request, pk):
    ticket = get_object_or_404(
        request.user.requests, pk=pk, status__in=OPEN_STATES,
    )
    ticket.status = Ticket.Status.CANCELLED
    ticket.save(update_fields=["status"])
    return redirect(ticket)


@login_required
@require_POST
@transaction.atomic
def resolve(request, pk):
    ticket = get_object_or_404(
        request.user.requests, pk=pk, status=Ticket.Status.IN_PROGRESS,
    )
    ticket.status = Ticket.Status.RESOLVED
    ticket.save(update_fields=["status"])
    return redirect(ticket)
