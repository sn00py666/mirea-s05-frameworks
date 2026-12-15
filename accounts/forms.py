from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class EmailMixin:
    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        others = User.objects.exclude(pk=self.instance.pk)
        if others.filter(email__iexact=email).exists():
            raise forms.ValidationError("Эта почта уже зарегистрирована.")
        return email


class SignupForm(EmailMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "display_name", "email")


class ProfileForm(EmailMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ("display_name", "email")
