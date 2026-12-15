from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView

from portal.mixins import DataMixin
from .forms import ProfileForm, SignupForm


class SignupView(DataMixin, CreateView):
    title = "Регистрация"
    form_class = SignupForm
    template_name = "registration/form.html"
    success_url = reverse_lazy("registered")


class ProfileView(LoginRequiredMixin, DataMixin, UpdateView):
    title = "Мой профиль"
    form_class = ProfileForm
    template_name = "registration/form.html"
    success_url = reverse_lazy("profile")

    def get_object(self):
        return self.request.user

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.user.has_perm("accounts.view_summary"):
            data["active"] = self.request.user.requests.open().count()
        return data
