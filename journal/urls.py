from django.urls import path

from . import views

app_name = "journal"
urlpatterns = [
    path("", views.TicketList.as_view(), name="index"),
    path("new/", views.TicketCreate.as_view(), name="create"),
    path("<int:pk>/", views.TicketDetail.as_view(), name="detail"),
    path("<int:pk>/edit/", views.TicketUpdate.as_view(), name="edit"),
    path("<int:pk>/assign/", views.assign, name="assign"),
    path("<int:pk>/cancel/", views.cancel, name="cancel"),
    path("<int:pk>/resolve/", views.resolve, name="resolve"),
]
