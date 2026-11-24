"""Регистронезависимый поиск кириллицы в SQLite."""

from django.db.models import CharField, TextField, Transform
from django.db.backends.signals import connection_created
from django.dispatch import receiver


@CharField.register_lookup
@TextField.register_lookup
class CaseFold(Transform):
    lookup_name = "casefold"
    function = "UNICODE_CASEFOLD"
    output_field = TextField()


def casefold(value):
    return value.casefold() if value is not None else None


@receiver(connection_created)
def register_casefold(sender, connection, **kwargs):
    if connection.vendor == "sqlite":
        connection.connection.create_function(
            "UNICODE_CASEFOLD", 1, casefold,
            deterministic=True,
        )
