from django.db import migrations, models
import django.core.validators


def add_default_technologies(apps, schema_editor):
    Technology = apps.get_model("website", "Technology")
    defaults = [
        ("Python", "python", "python", 1),
        ("Django", "django", "django", 2),
        ("HTML", "html", "html5", 3),
        ("CSS", "css", "css", 4),
        ("JavaScript", "javascript", "javascript", 5),
        ("Bootstrap", "bootstrap", "bootstrap", 6),
        ("Figma", "figma", "figma", 7),
        ("WordPress", "wordpress", "wordpress", 8),
        ("WhatsApp Business Automation", "whatsapp-business", "whatsapp", 9),
        ("Antigravity", "antigravity", "", 10),
        ("Claude", "claude", "", 11),
        ("Codex", "codex", "", 12),
    ]
    for name, slug, logo_slug, order in defaults:
        Technology.objects.get_or_create(
            slug=slug,
            defaults={"name": name, "logo_slug": logo_slug, "display_order": order},
        )


def remove_default_technologies(apps, schema_editor):
    Technology = apps.get_model("website", "Technology")
    Technology.objects.filter(slug__in=[
        "python", "django", "html", "css", "javascript", "bootstrap", "figma",
        "wordpress", "whatsapp-business", "antigravity", "claude", "codex",
    ]).delete()


class Migration(migrations.Migration):
    dependencies = [("website", "0004_portfolioproject_approach_portfolioproject_challenge_and_more")]

    operations = [
        migrations.CreateModel(
            name="Technology",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=80)),
                ("slug", models.SlugField(max_length=80, unique=True)),
                ("logo_slug", models.SlugField(blank=True, help_text="Optional built-in logo key. Leave blank when uploading a logo below.", max_length=80)),
                ("logo_file", models.FileField(blank=True, help_text="Upload an SVG, PNG, or WebP brand mark. Uploaded logos take precedence over built-in logos.", upload_to="technology-logos/", validators=[django.core.validators.FileExtensionValidator(["svg", "png", "webp"])])),
                ("is_active", models.BooleanField(default=True)),
                ("display_order", models.PositiveIntegerField(default=0)),
            ],
            options={"verbose_name": "technology / tool", "verbose_name_plural": "technologies and tools", "ordering": ("display_order", "name")},
        ),
        migrations.RunPython(add_default_technologies, remove_default_technologies),
    ]
