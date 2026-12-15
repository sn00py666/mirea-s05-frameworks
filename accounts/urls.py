from django.urls import include, path
from django.views.generic import TemplateView

from .views import ProfileView, SignupView

urlpatterns = [
    path("signup/", SignupView.as_view(), name="signup"),
    path("registered/", TemplateView.as_view(
        template_name="registration/registered.html",
    ), name="registered"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("", include("django.contrib.auth.urls")),
]
