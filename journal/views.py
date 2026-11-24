from django.http import Http404
from django.shortcuts import render

from portal.data import ticket_list


def index(request):
    return render(request, "journal/list.html", {"tickets": ticket_list()})


def detail(request, pk):
    ticket = next((item for item in ticket_list() if item.id == pk), None)
    if ticket is None:
        raise Http404("Заявка не найдена")
    return render(request, "journal/detail.html", {"ticket": ticket})
