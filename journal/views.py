from django.http import Http404
from django.shortcuts import render

from portal.data import get_ticket, ticket_list


def index(request):
    return render(request, "journal/list.html", {"tickets": ticket_list()})


def detail(request, pk):
    ticket = get_ticket(pk)
    if ticket is None:
        raise Http404("Заявка не найдена")
    return render(request, "journal/detail.html", {"ticket": ticket})
