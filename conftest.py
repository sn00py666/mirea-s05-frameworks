import pytest

from accounts.models import User
from journal.models import Ticket
from people.models import Category, Specialist


@pytest.fixture
def owner(db):
    return User.objects.create_user(
        "anna", "anna@example.org", display_name="Анна",
    )


@pytest.fixture
def other(db):
    return User.objects.create_user("ivan", "ivan@example.org")


@pytest.fixture
def ticket(owner):
    network = Category.objects.create(code="net", name="Сеть")
    return Ticket.objects.create(
        owner=owner, title="Нет сети", description="Не работает Wi-Fi",
        category=network, affected_users=1,
    )


@pytest.fixture
def engineer(ticket):
    person = Specialist.objects.create(name="Иван", max_active=1)
    person.skills.add(ticket.category)
    return person
