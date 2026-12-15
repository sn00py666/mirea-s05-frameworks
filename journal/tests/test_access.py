import pytest
from django.urls import resolve, reverse

from journal.models import Ticket
from journal.views import TicketList


def test_model_and_manager(ticket, owner):
    assert str(ticket) == f"№{ticket.pk} Нет сети"
    assert owner.requests.get() == ticket
    assert Ticket.objects.open().search("СЕТИ").get() == ticket
    assert ticket.category.tickets.get() == ticket


def test_route_and_list(client, ticket, owner, other):
    url = reverse("journal:index")
    assert resolve(url).func.view_class is TicketList
    client.force_login(owner)
    assert list(client.get(url).context["tickets"]) == [ticket]
    client.force_login(other)
    assert not client.get(url).context["tickets"]


@pytest.mark.parametrize("suffix", ["", "edit/", "cancel/", "assign/",
                                    "resolve/"])
def test_foreign_ticket(client, ticket, other, suffix):
    client.force_login(other)
    url = ticket.get_absolute_url() + suffix
    if suffix in ("", "edit/"):
        assert client.get(url).status_code == 404
    if suffix:
        assert client.post(url).status_code == 404
    ticket.refresh_from_db()
    assert ticket.status == "new"


def test_owner_from_session(client, ticket, other):
    client.force_login(other)
    data = {
        "title": "Проверка", "description": ticket.description,
        "category": ticket.category_id, "affected_users": 2,
        "created_at": ticket.created_at.isoformat(),
        "owner": ticket.owner_id,
    }
    assert client.post(reverse("journal:create"), data).status_code == 302
    assert Ticket.objects.get(title=data["title"]).owner == other


@pytest.mark.parametrize("url", [
    "/tickets/", "/tickets/new/", "/tickets/1/", "/tickets/1/edit/",
    "/accounts/profile/",
])
def test_guest(client, db, url):
    response = client.get(url)
    assert response.url == reverse("login") + "?next=" + url


@pytest.mark.parametrize("url", ["/", "/specialists/", "/stats/"])
def test_public(client, db, url):
    assert client.get(url).status_code == 200


def test_pagination_keeps_filters(client, owner, ticket):
    for i in range(5):
        Ticket.objects.create(owner=owner, category=ticket.category,
                              title=f"Сеть {i}", description="Проверка сети")
    client.force_login(owner)
    page = client.get("/tickets/?category=net&sort=newest")
    assert "category=net&amp;sort=newest&amp;page=2" in page.content.decode()
    assert page.context["title"] == "Журнал заявок"
    assert page.context["page_obj"].paginator.count == 6
