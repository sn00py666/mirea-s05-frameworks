from django.http import Http404
from django.shortcuts import render

from portal.data import specialist_list


def index(request):
    return render(request, "people/list.html",
                  {"specialists": specialist_list()})


def detail(request, pk):
    specialist = next(
        (item for item in specialist_list() if item.id == pk), None,
    )
    if specialist is None:
        raise Http404("Специалист не найден")
    return render(request, "people/detail.html", {"specialist": specialist})
