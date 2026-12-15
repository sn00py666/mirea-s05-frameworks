import pytest

from accounts.models import User


@pytest.mark.parametrize("url, status", [
    ("/", 200), ("/tickets/", 200), ("/tickets/1/", 200),
    ("/specialists/", 200), ("/specialists/1/", 200),
    ("/tickets/999999/", 404), ("/specialists/999999/", 404),
    ("/missing/", 404),
])
def test_pages_with_login(client, url, status):
    assert client.get(url).status_code == status


def test_ticket_title(client):
    assert "Не работает принтер" in client.get("/tickets/1/").content.decode()


@pytest.fixture(autouse=True)
def legacy_rows(db, client):
    from django.core.management import call_command

    call_command("import_legacy")
    client.force_login(User.objects.get(username="legacy"))
