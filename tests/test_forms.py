from datetime import timedelta

import pytest

from accounts.models import User
from django.core.management import call_command
from django.test import Client
from django.utils import timezone

from journal.models import Ticket
from people.models import Specialist


@pytest.fixture(autouse=True)
def seed(db, client):
    call_command("import_legacy")
    client.force_login(User.objects.get(username="legacy"))


@pytest.fixture
def payload():
    return {
        "title": "Не открывается редактор",
        "description": "Приложение завершает работу при запуске.",
        "category": "software",
        "affected_users": 20,
        "created_at": timezone.localtime().strftime("%Y-%m-%dT%H:%M:%S"),
    }


def test_get_filters_and_bad_date(client):
    response = client.get("/tickets/", {"q": "ПРИНТЕР", "status": "new"})
    assert [t.pk for t in response.context["tickets"]] == [1]
    response = client.get("/tickets/", {"since": "2026-02-30"})
    assert "since" in response.context["filter"].errors
    assert not response.context["tickets"]


def test_create_edit_cancel_and_priority(client, payload):
    response = client.post("/tickets/new/", payload)
    ticket = Ticket.objects.get(title=payload["title"])
    assert response.url == ticket.get_absolute_url()
    assert ticket.priority == Ticket.Priority.HIGH
    base = ticket.get_absolute_url()
    payload["affected_users"] = 2
    payload["title"] = "Редактор закрывается"
    assert client.post(base + "edit/", payload).status_code == 302
    ticket.refresh_from_db()
    assert ticket.title == payload["title"]
    assert ticket.priority == Ticket.Priority.LOW
    assert client.get(base + "cancel/").status_code == 405
    assert client.post(base + "cancel/").status_code == 302
    ticket.refresh_from_db()
    assert ticket.status == Ticket.Status.CANCELLED
    assert client.post(base + "edit/", payload).status_code == 404


def test_future_date_returns_field_error(client, payload):
    future = timezone.localtime() + timedelta(days=1)
    payload["created_at"] = future.strftime("%Y-%m-%dT%H:%M")
    before = Ticket.objects.count()
    response = client.post("/tickets/new/", payload)
    assert "created_at" in response.context["form"].errors
    assert Ticket.objects.count() == before


def test_capacity_released_on_cancellation(client, payload):
    person = Specialist.objects.get(pk=2)
    category = person.skills.first()
    current = person.tickets.filter(status=Ticket.Status.IN_PROGRESS).count()
    assert current
    person.max_active = current
    person.save(update_fields=["max_active"])
    payload["category"] = category.pk
    response = client.post("/tickets/new/", payload)
    target = response.url
    response = client.post(target + "assign/", {"specialist": person.pk})
    assert "specialist" in response.context["assignment"].errors
    active = person.tickets.filter(status=Ticket.Status.IN_PROGRESS).first()
    response = client.post(active.get_absolute_url() + "cancel/")
    assert response.status_code == 302
    response = client.post(target + "assign/", {"specialist": person.pk})
    assert response.status_code == 302
    assert client.post(target + "resolve/").status_code == 302
    assert Ticket.objects.get(title=payload["title"]).status == (
        Ticket.Status.RESOLVED)


def test_csrf_and_missing_ticket():
    client = Client(enforce_csrf_checks=True)
    client.force_login(User.objects.get(username="legacy"))
    page = client.get("/tickets/new/")
    assert b"csrfmiddlewaretoken" in page.content
    assert client.post("/tickets/new/", {}).status_code == 403
    assert client.get("/tickets/99999/edit/").status_code == 404
