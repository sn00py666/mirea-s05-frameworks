from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from portal import views

handler404 = views.not_found

urlpatterns = [
    path("accounts/", include("accounts.urls")),
    path("admin/", admin.site.urls),
    path("", views.HomeView.as_view(), name="home"),
    path("stats/", views.stats, name="stats"),
    path("tickets/", include("journal.urls")),
    path("specialists/", include("people.urls")),
]

if settings.DEBUG:
    from debug_toolbar.toolbar import debug_toolbar_urls

    urlpatterns += debug_toolbar_urls()
