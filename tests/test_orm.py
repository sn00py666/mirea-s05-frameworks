from contextlib import closing

import pytest

from accounts.models import User
from django.core.management import call_command
from django.core.management.base import CommandError

from db.database import connect
from journal.models import Ticket
from people.models import Specialist


@pytest.fixture
def imported(db, client):
    call_command("import_legacy")
    client.force_login(User.objects.get(username="legacy"))


def test_preserves_legacy_keys_and_links(imported):
    with closing(connect()) as legacy:
        original = list(legacy.execute(
            "SELECT id, category, assigned_to FROM tickets ORDER BY id",
        ))
        skills = list(legacy.execute(
            "SELECT specialist_id, category_code FROM specialist_categories "
            "ORDER BY specialist_id, category_code",
        ))
    assert list(Ticket.objects.order_by("pk").values_list(
        "pk", "category_id", "assigned_to_id",
    )) == [tuple(row) for row in original]
    through = Specialist.skills.through
    assert list(through.objects.order_by(
        "specialist_id", "category_id",
    ).values_list("specialist_id", "category_id")) == [
        tuple(row) for row in skills
    ]
    with pytest.raises(CommandError):
        call_command("import_legacy")


def test_workload_and_stats(imported, client):
    response = client.get("/specialists/?category=network&available=1")
    assert response.context["specialists"]
    for person in response.context["specialists"]:
        assert person.active < person.max_active
        assert "Сеть" in person.categories
    assert client.get("/stats/").context["total"] == Ticket.objects.count()


def test_orm_crud_in_isolated_database(imported):
    ticket = Ticket.objects.create(
        owner=User.objects.get(username="legacy"),
        title="Проверка ORM", description="Учебная запись для проверки.",
        category_id="software", affected_users=20,
    )
    assert Ticket.objects.get(pk=ticket.pk).priority == "high"
    assert ticket.category.tickets.filter(pk=ticket.pk).exists()
    ticket.affected_users = 4
    ticket.save(update_fields={"affected_users"})
    ticket.refresh_from_db()
    assert ticket.priority == "low"
    ticket_id = ticket.pk
    ticket.delete()
    assert not Ticket.objects.filter(pk=ticket_id).exists()


def test_cyrillic_filter(imported, client):
    response = client.get("/tickets/", {"q": "ПРИНТЕР", "status": "new"})
    assert [ticket.pk for ticket in response.context["tickets"]] == [1]


def test_ordering_and_paging(imported, client):
    first = client.get("/tickets/", {"sort": "newest"})
    second = client.get("/tickets/", {"sort": "newest", "page": 2})
    assert len(first.context["tickets"]) == 5
    assert len(second.context["tickets"]) == 5
    assert first.context["tickets"][0].pk == (
        Ticket.objects.order_by("-created_at", "-pk").first().pk
    )
    assert set(first.context["tickets"]).isdisjoint(second.context["tickets"])


def test_specialist_url_and_admin(imported, admin_client):
    person = Specialist.objects.get(pk=1)
    assert admin_client.get(person.get_absolute_url()).status_code == 200
    response = admin_client.get(
        "/admin/journal/ticket/", {"q": "ПРИНТЕР", "status__exact": "new"},
    )
    assert response.context["cl"].result_count == 1
    response = admin_client.get("/admin/people/specialist/1/change/")
    assert response.status_code == 200


def test_related_filters_pagination_and_person_search(imported, client):
    def get_list(**parameters):
        return client.get("/tickets/", parameters).context["page_obj"]

    page = get_list()
    assert page.paginator.count == 12
    assert len(page.object_list) == 5
    assert get_list(page=2).number == 2
    assert not get_list(status="wrong").object_list
    result = get_list(status="new", category="hardware").object_list
    assert result and all(t.category_id == "hardware" for t in result)
    response = client.get("/specialists/", {"q": "СЕТЕВОЙ", "sort": "load"})
    assert len(response.context["specialists"]) == 1
    stats = client.get("/stats/").context["categories"]
    assert sum(row["count"] for row in stats) == 12
    filtered = client.get("/stats/", {"min_count": "4"})
    assert list(filtered.context["categories"]) == [
        row for row in stats if row["count"] >= 4
    ]
    assert filtered.context["total"] == 12
