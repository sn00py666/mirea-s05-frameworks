from django.db import migrations
from django.utils.text import slugify


def allocate_slugs(apps, schema_editor):
    Specialist = apps.get_model("people", "Specialist")
    alias = schema_editor.connection.alias
    for specialist in Specialist.objects.using(alias).order_by("pk"):
        specialist.slug = (
            f"{slugify(specialist.name, allow_unicode=True) or 'specialist'}"
            f"-{specialist.pk}"
        )
        specialist.save(using=alias, update_fields=["slug"])


class Migration(migrations.Migration):
    dependencies = [("people", "0002_specialist_slug")]
    operations = [migrations.RunPython(allocate_slugs, migrations.RunPython.noop)]
