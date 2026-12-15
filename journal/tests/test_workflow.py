import pytest
from django.utils import timezone

from journal.models import Ticket
from people.models import Category, Specialist
from tickets import select_priority


@pytest.mark.parametrize("users, stopped, priority", [
    (4, False, "low"), (5, False, "medium"), (19, False, "medium"),
    (20, False, "high"), (1, True, "high"),
])
def test_priority_boundaries(users, stopped, priority):
    assert select_priority(users, stopped) == priority


@pytest.fixture(autouse=True)
def login(client, owner):
    client.force_login(owner)


def test_wrong_skill(client, ticket, engineer):
    engineer.skills.clear()
    response = client.post(ticket.get_absolute_url() + "assign/",
                           {"specialist": engineer.pk})
    assert "specialist" in response.context["assignment"].errors
    ticket.refresh_from_db()
    assert ticket.status == "new"
    assert ticket.assigned_to is None


def test_workflow(client, ticket, engineer):
    url = ticket.get_absolute_url()
    response = client.post(url + "assign/", {"specialist": engineer.pk})
    assert response.url == url
    ticket.refresh_from_db()
    assert ticket.status == "in_progress"
    assert client.post(url + "resolve/").status_code == 302
    assert client.post(url + "cancel/").status_code == 404
    ticket.refresh_from_db()
    assert ticket.status == "resolved"
    assert ticket.assigned_to == engineer


def test_open_since_today(client, ticket):
    for status, days in [("cancelled", 0), ("new", 1)]:
        Ticket.objects.create(
            owner=ticket.owner,
            title="Проверка", description="Запись для фильтра",
            category=ticket.category, status=status,
            created_at=ticket.created_at - timezone.timedelta(days=days),
        )
    day = timezone.localdate(ticket.created_at)
    page = client.get("/tickets/", {"active": "on", "since": day})
    assert list(page.context["tickets"]) == [ticket]


def test_short_title(client, ticket):
    response = client.post("/tickets/new/", {
        "title": "Пк", "description": ticket.description,
        "category": ticket.category_id, "affected_users": 1,
        "created_at": ticket.created_at.isoformat(),
    })
    assert list(response.context["form"].errors) == ["title"]
    assert Ticket.objects.count() == 1


def test_partial_save(ticket):
    ticket.affected_users = 5
    ticket.work_stopped = True
    ticket.save(update_fields=["affected_users"])
    ticket.refresh_from_db()
    assert ticket.work_stopped is False
    assert ticket.priority == "medium"


def test_save_both_inputs(ticket):
    ticket.affected_users = 20
    ticket.work_stopped = False
    ticket.save(update_fields=["affected_users", "work_stopped"])
    ticket.refresh_from_db()
    assert ticket.priority == "high"


def test_locked_category(client, ticket, engineer):
    other = Category.objects.create(code="pc", name="Компьютеры")
    url = ticket.get_absolute_url()
    client.post(url + "assign/", {"specialist": engineer.pk})
    response = client.post(url + "edit/", {
        "title": "Изменённая тема", "description": ticket.description,
        "category": other.pk, "affected_users": 2,
        "created_at": ticket.created_at.isoformat(),
    })
    assert response.status_code == 302
    ticket.refresh_from_db()
    assert ticket.title == "Изменённая тема"
    assert ticket.category_id == "net"


def test_duplicate_names(engineer):
    second = Specialist.objects.create(name=engineer.name, max_active=2)
    assert second.slug == engineer.slug + "-2"


def test_admin_limits(admin_client, ticket, engineer):
    other = Category.objects.create(code="pc", name="Компьютеры")
    engineer.skills.add(other)
    engineer.max_active = 2
    engineer.save()
    for i in range(2):
        Ticket.objects.create(
            owner=ticket.owner,
            title=f"Сеть {i}", description=ticket.description,
            category=ticket.category, status="in_progress",
            assigned_to=engineer,
        )
    url = f"/admin/people/specialist/{engineer.pk}/change/"
    response = admin_client.post(url, {
        "name": engineer.name, "skills": [other.pk], "max_active": 1,
        "tickets-TOTAL_FORMS": 2, "tickets-INITIAL_FORMS": 2,
    })
    errors = response.context["adminform"].form.errors
    assert "skills" in errors and "max_active" in errors
    engineer.refresh_from_db()
    assert engineer.max_active == 2
    assert ticket.category in engineer.skills.all()


def test_admin_categories(admin_client, ticket, engineer):
    url = "/admin/people/"
    listing = admin_client.get(url + "specialist/")
    assert "Сеть" in listing.content.decode()
    page = admin_client.get(url + "category/net/change/")
    assert "code" in page.context["adminform"].readonly_fields


def test_admin_ticket(admin_client, ticket, engineer):
    url = "/admin/journal/ticket/"
    page = admin_client.get(url)
    assert ticket in page.context["cl"].result_list
    change = url + str(ticket.pk) + "/change/"
    page = admin_client.get(change)
    assert "category" in page.context["adminform"].form.fields
    ticket.assigned_to = engineer
    ticket.status = "in_progress"
    ticket.save()
    page = admin_client.get(change)
    assert "category" in page.context["adminform"].readonly_fields


def test_import_errors(db, tmp_path):
    import sqlite3

    from django.core.management import call_command
    from django.core.management.base import CommandError

    source = tmp_path / "broken.sqlite"
    with pytest.raises(CommandError, match="не найдена"):
        call_command("import_legacy", source=source)
    connection = sqlite3.connect(source)
    try:
        connection.executescript("""
            PRAGMA foreign_keys = OFF;
            CREATE TABLE categories(id INTEGER PRIMARY KEY);
            CREATE TABLE tickets(category INTEGER REFERENCES categories(id));
            INSERT INTO tickets VALUES (42);
        """)
    finally:
        connection.close()
    with pytest.raises(CommandError, match="внешние ключи"):
        call_command("import_legacy", source=source)
    assert not Ticket.objects.exists()
