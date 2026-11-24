from django.urls import include, path

from portal import views

handler404 = views.not_found

urlpatterns = [
    path("", views.home, name="home"),
    path("stats/", views.stats, name="stats"),
    path("tickets/", include("journal.urls")),
    path("specialists/", include("people.urls")),
]
