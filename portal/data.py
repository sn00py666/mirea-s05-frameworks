"""Доступ веб-слоя к демонстрационным данным консольной версии."""

from django.conf import settings

from storage import load_specialists, load_tickets
from tickets import sort_tickets

DATA = settings.BASE_DIR / "data"


def ticket_list():
    return sort_tickets(load_tickets(DATA / "tickets.json"))


def specialist_list():
    return list(load_specialists(DATA / "specialists.json").values())
