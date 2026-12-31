from pathlib import Path

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models

from cloudinary_storage.storage import RawMediaCloudinaryStorage



class PortfolioProject(models.Model):
    title = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160, unique=True)
    category = models.CharField(max_length=90, blank=True)
    description = models.TextField(max_length=1200)
    role = models.CharField(max_length=180, blank=True, help_text="Your role or contribution to this project.")
    challenge = models.TextField(max_length=1800, blank=True)
    approach = models.TextField(max_length=1800, blank=True)
    outcome = models.TextField(max_length=1800, blank=True)
    image = models.ImageField(upload_to="projects/%Y/%m/", blank=True)
    image_alt = models.CharField(max_length=180, blank=True)
    technology_list = models.CharField(max_length=400, blank=True, help_text="Separate technologies with commas.")
    live_url = models.URLField(blank=True)
    source_url = models.URLField(blank=True, verbose_name="Source code URL")
    featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("display_order", "-created_at")

    def __str__(self):
        return self.title

    @property
    def number(self):
        return f"{self.display_order + 1:02d}"

    @property
    def tools(self):
        return [item.strip() for item in self.technology_list.split(",") if item.strip()]

    def clean(self):
        super().clean()
        if self.is_published and not self.image:
            raise ValidationError({"image": "Add a project image before publishing this project."})


class ExperienceEntry(models.Model):
    organization = models.CharField(max_length=160)
    role_title = models.CharField(max_length=160, blank=True)
    location = models.CharField(max_length=160, blank=True)
    description = models.TextField(max_length=1500, blank=True)
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    is_current = models.BooleanField(default=False)
    is_published = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "-start_date", "organization")
        verbose_name = "experience entry"
        verbose_name_plural = "experience entries"

    def __str__(self):
        return f"{self.role_title} at {self.organization}" if self.role_title else self.organization

    def clean(self):
        super().clean()
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "End date must be after the start date."})
        if self.is_current:
            self.end_date = None


class Certification(models.Model):
    name = models.CharField(max_length=180)
    issuer = models.CharField(max_length=160)
    issued = models.CharField(max_length=80, blank=True, help_text="For example: June 2026")
    credential_url = models.URLField(blank=True)
    is_published = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "name")
        verbose_name = "certification"
        verbose_name_plural = "certifications"

    def __str__(self):
        return self.name


class Testimonial(models.Model):
    client_name = models.CharField(max_length=120)
    client_role = models.CharField(max_length=160, blank=True)
    quote = models.TextField(max_length=1200)
    is_published = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("display_order", "-created_at")

    def __str__(self):
        return f"Testimonial from {self.client_name}"


class ContactMessage(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "New"
        READ = "read", "Read"
        REPLIED = "replied", "Replied"

    class EmailStatus(models.TextChoices):
        NOT_CONFIGURED = "not_configured", "Resend not configured"
        SENT = "sent", "Notification sent"
        FAILED = "failed", "Notification failed"

    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    service = models.CharField(max_length=100, blank=True)
    message = models.TextField(max_length=5000)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.NEW)
    email_status = models.CharField(max_length=20, choices=EmailStatus.choices, default=EmailStatus.NOT_CONFIGURED)
    email_error = models.CharField(max_length=500, blank=True)
    resend_email_id = models.CharField(max_length=120, blank=True)
    received_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-received_at",)

    def __str__(self):
        return f"{self.full_name} · {self.received_at:%Y-%m-%d %H:%M}"


class PortfolioSettings(models.Model):
    full_name = models.CharField(max_length=120, default="Amaljith A M")
    resume_file = models.FileField(
        upload_to="resumes/",
        blank=True,
        validators=[FileExtensionValidator(["pdf"])],
        help_text="PDF only, up to 10 MB. The file is downloaded through the portfolio route.",
    )
    resume_is_public = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "portfolio settings"
        verbose_name_plural = "portfolio settings"

    def __str__(self):
        return "Portfolio settings"

    def clean(self):
        super().clean()
        if self.resume_file and self.resume_file.size > 10 * 1024 * 1024:
            raise ValidationError({"resume_file": "Resume files must be 10 MB or smaller."})

    def save(self, *args, **kwargs):
        self.pk = 1
        return super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class Technology(models.Model):
    name = models.CharField(max_length=80)
    slug = models.SlugField(max_length=80, unique=True)
    logo_slug = models.SlugField(max_length=80, blank=True, help_text="Optional built-in logo key. Leave blank when uploading a logo below.")
    logo_file = models.FileField(
        upload_to="technology-logos/",
        blank=True,
        validators=[FileExtensionValidator(["svg", "png", "webp"])],
        help_text="Upload an SVG, PNG, or WebP brand mark. Uploaded logos take precedence over built-in logos.",
    )
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "name")
        verbose_name = "technology / tool"
        verbose_name_plural = "technologies and tools"

    def __str__(self):
        return self.name
