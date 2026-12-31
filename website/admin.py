from django.contrib import admin

from .models import Certification, ContactMessage, ExperienceEntry, PortfolioProject, PortfolioSettings, Technology, Testimonial

admin.site.site_header = "Amaljith Portfolio Dashboard"
admin.site.site_title = "Portfolio Admin"
admin.site.index_title = "Manage portfolio content"


@admin.register(PortfolioProject)
class PortfolioProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "featured", "is_published", "display_order", "updated_at")
    list_filter = ("is_published", "featured", "category")
    list_editable = ("featured", "display_order")
    search_fields = ("title", "category", "description", "technology_list")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Project", {"fields": ("title", "slug", "category", "description", "role", "technology_list")}),
        ("Case study", {"fields": ("challenge", "approach", "outcome"), "description": "These sections are optional and only appear on the public project page when filled in."}),
        ("Images and links", {"fields": ("image", "image_alt", "live_url", "source_url")}),
        ("Publishing", {"fields": ("featured", "is_published", "display_order", "created_at", "updated_at")}),
    )


@admin.register(ExperienceEntry)
class ExperienceEntryAdmin(admin.ModelAdmin):
    list_display = ("organization", "role_title", "location", "start_date", "end_date", "is_current", "is_published")
    list_filter = ("is_published", "is_current")
    list_editable = ("is_published",)
    search_fields = ("organization", "role_title", "location", "description")
    ordering = ("display_order", "-start_date", "organization")


@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    list_display = ("name", "issuer", "issued", "is_published", "display_order")
    list_filter = ("is_published", "issuer")
    list_editable = ("is_published", "display_order")
    search_fields = ("name", "issuer")


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("client_name", "client_role", "is_published", "display_order", "created_at")
    list_filter = ("is_published",)
    list_editable = ("is_published", "display_order")
    search_fields = ("client_name", "client_role", "quote")
    readonly_fields = ("created_at",)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "service", "status", "email_status", "received_at")
    list_filter = ("status", "email_status", "received_at")
    search_fields = ("full_name", "email", "phone", "service", "message")
    readonly_fields = (
        "full_name", "email", "phone", "service", "message", "email_status",
        "email_error", "resend_email_id", "received_at",
    )
    fields = readonly_fields + ("status",)
    ordering = ("-received_at",)
    list_per_page = 50

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


@admin.register(PortfolioSettings)
class PortfolioSettingsAdmin(admin.ModelAdmin):
    list_display = ("full_name", "resume_is_public", "updated_at")
    fields = ("full_name", "resume_file", "resume_is_public", "updated_at")
    readonly_fields = ("updated_at",)

    def has_add_permission(self, request):
        return not PortfolioSettings.objects.exists()


@admin.register(Technology)
class TechnologyAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "display_order")
    list_editable = ("is_active", "display_order")
    list_filter = ("is_active",)
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    list_per_page = 40
    fieldsets = (
        ("Technology or tool", {"fields": ("name", "slug")}),
        ("Brand mark", {"fields": ("logo_file", "logo_slug"), "description": "Upload the official SVG, PNG, or WebP logo. If there is no upload, the matching built-in brand mark is used."}),
        ("Display", {"fields": ("is_active", "display_order"), "description": "Lower display order values appear earlier in the Home page marquee."}),
    )
