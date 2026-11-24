from django.http import Http404
from django.shortcuts import render

from db.import_json import CATEGORIES
from portal.data import get_specialist, specialist_list


def index(request):
    category = request.GET.get("category", "")
    available = request.GET.get("available") == "1"
    return render(request, "people/list.html", {
        "specialists": specialist_list(category, available),
        "categories": CATEGORIES.items(), "selected": category,
        "available": available,
    })


def detail(request, pk):
    specialist = get_specialist(pk)
    if specialist is None:
        raise Http404("Специалист не найден")
    return render(request, "people/detail.html", {"specialist": specialist})
