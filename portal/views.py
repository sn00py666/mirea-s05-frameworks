from django.shortcuts import render


def home(request):
    return render(request, "portal/home.html")


def not_found(request, exception):
    return render(request, "404.html", status=404)


def stats(request):
    from .data import statistics

    counts = statistics()
    return render(request, "portal/stats.html", {
        "counts": counts, "total": sum(count for _, count in counts),
    })
