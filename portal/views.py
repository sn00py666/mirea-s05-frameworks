from django.shortcuts import render


def home(request):
    return render(request, "portal/home.html")


def not_found(request, exception):
    return render(request, "404.html", status=404)
