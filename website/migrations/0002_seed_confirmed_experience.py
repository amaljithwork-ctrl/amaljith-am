from django.db import migrations


def add_confirmed_experience(apps, schema_editor):
    ExperienceEntry = apps.get_model("website", "ExperienceEntry")
    ExperienceEntry.objects.get_or_create(
        organization="Softzane Solutions",
        defaults={
            "location": "Kollam, Kerala, India",
            "is_published": True,
            "display_order": 0,
        },
    )


def remove_seeded_experience(apps, schema_editor):
    ExperienceEntry = apps.get_model("website", "ExperienceEntry")
    ExperienceEntry.objects.filter(
        organization="Softzane Solutions",
        role_title="",
        location="Kollam, Kerala, India",
        description="",
    ).delete()


class Migration(migrations.Migration):
    dependencies = [("website", "0001_initial")]

    operations = [migrations.RunPython(add_confirmed_experience, remove_seeded_experience)]
