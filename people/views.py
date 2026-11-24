from django.db.models import Count, F, Q
from django.shortcuts import get_object_or_404, render

from .models import Category, Specialist


def with_workload():
    return Specialist.objects.prefetch_related("skills").annotate(
        active=Count("tickets", filter=Q(tickets__status="in_progress")),
    )


def index(request):
    category = request.GET.get("category", "")
    available = request.GET.get("available") == "1"
    specialists = with_workload()
    query = request.GET.get("q", "").strip().casefold()
    if query:
        specialists = specialists.filter(name__casefold__contains=query)
    if request.GET.get("sort") == "load":
        specialists = specialists.order_by("active", "name", "pk")
    else:
        specialists = specialists.order_by("name")
    if category:
        specialists = specialists.filter(skills__pk=category)
    if available:
        specialists = specialists.filter(active__lt=F("max_active"))
    return render(request, "people/list.html", {
        "specialists": specialists, "categories": Category.objects.values_list(
            "code", "name"), "selected": category, "available": available,
        "q": request.GET.get("q", ""),
    })


def detail(request, **lookup):
    specialist = get_object_or_404(with_workload(), **lookup)
    return render(request, "people/detail.html", {"specialist": specialist})
