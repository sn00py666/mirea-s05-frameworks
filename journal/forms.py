from django import forms
from django.utils import timezone

from people.models import Category, Specialist

from .models import Ticket

SORTS = [
    ("priority", "По приоритету"),
    ("newest", "Сначала новые"),
    ("oldest", "Сначала ранние"),
]


class TicketFilterForm(forms.Form):
    q = forms.CharField(
        label="Поиск", required=False, max_length=150,
        widget=forms.TextInput(attrs={"placeholder": "Тема или описание"}),
    )
    status = forms.ChoiceField(
        label="Статус", required=False,
        choices=[("", "Все"), *Ticket.Status.choices],
    )
    category = forms.ModelChoiceField(
        label="Категория", required=False, empty_label="Все",
        queryset=Category.objects.all(),
    )
    since = forms.DateField(
        label="Создана с", required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    sort = forms.ChoiceField(
        label="Сортировка", required=False, choices=SORTS,
    )
    active = forms.BooleanField(label="Только открытые", required=False)


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = (
            "title", "description", "category", "affected_users",
            "work_stopped", "created_at",
        )
        widgets = {
            "title": forms.TextInput(
                attrs={"placeholder": "Кратко о проблеме"},
            ),
            "description": forms.Textarea(attrs={"rows": 4}),
            "created_at": forms.DateTimeInput(
                attrs={"type": "datetime-local", "step": "1"},
                format="%Y-%m-%dT%H:%M:%S",
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.assigned_to_id:
            self.fields["category"].disabled = True

    def clean_created_at(self):
        created_at = self.cleaned_data["created_at"]
        if created_at > timezone.now():
            raise forms.ValidationError("Дата заявки не может быть в будущем.")
        return created_at


class AssignmentForm(forms.Form):
    specialist = forms.ModelChoiceField(
        label="Исполнитель", queryset=Specialist.objects.none(),
        empty_label="Выберите специалиста",
    )

    def __init__(self, *args, ticket, **kwargs):
        super().__init__(*args, **kwargs)
        self.ticket = ticket
        self.fields["specialist"].queryset = Specialist.objects.filter(
            skills=ticket.category_id,
        )

    def clean_specialist(self):
        specialist = self.cleaned_data["specialist"]
        active = specialist.tickets.filter(
            status=Ticket.Status.IN_PROGRESS,
        ).exclude(pk=self.ticket.pk).count()
        if active >= specialist.max_active:
            raise forms.ValidationError(
                "У специалиста исчерпан лимит активных заявок.",
            )
        return specialist
