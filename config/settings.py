"""Settings for the portfolio foundation."""
import os
from pathlib import Path
from django.urls import reverse_lazy

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = (
    os.environ.get("DJANGO_SECRET_KEY")
    or os.environ.get("SECRET_KEY")
    or "local-development-only-change-before-deploy"
)
debug_setting = os.environ.get("DJANGO_DEBUG", os.environ.get("DEBUG"))
DEBUG = (
    debug_setting.lower() == "true"
    if debug_setting is not None
    else not any(key in os.environ for key in ("RENDER", "VERCEL"))
)
allowed_hosts_setting = os.environ.get(
    "DJANGO_ALLOWED_HOSTS", os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1")
)
ALLOWED_HOSTS = [host.strip() for host in allowed_hosts_setting.split(",") if host.strip()]
render_hostname = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
deployment_hosts = [
    render_hostname,
    os.environ.get("VERCEL_URL"),
    os.environ.get("VERCEL_PROJECT_PRODUCTION_URL"),
]
for hostname in deployment_hosts:
    if hostname:
        hostname = hostname.removeprefix("https://").removeprefix("http://").rstrip("/")
        if hostname not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(hostname)

INSTALLED_APPS = [
    "unfold",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "website",
    "cloudinary_storage",
    "cloudinary",
]

UNFOLD = {
    "SITE_TITLE": "Amaljith Portfolio Dashboard",
    "SITE_HEADER": "Amaljith A M",
    "SITE_SUBHEADER": "Portfolio management",
    "SITE_SYMBOL": "dashboard",
    "SITE_URL": "/",
    "THEME": "light",
    "THEME_ACCENT": "orange",
    "THEME_BASE": "stone",
    "BORDER_RADIUS": "12px",
    "COLORS": {
        "base": {
            "50": "oklch(98.5% .006 80)",
            "100": "oklch(96.8% .008 78)",
            "200": "oklch(92.8% .012 76)",
            "300": "oklch(87.5% .016 74)",
            "400": "oklch(70.5% .02 72)",
            "500": "oklch(56% .022 70)",
            "600": "oklch(45% .022 68)",
            "700": "oklch(37% .02 66)",
            "800": "oklch(28% .018 64)",
            "900": "oklch(21% .016 62)",
            "950": "oklch(14% .012 60)",
        },
        "primary": {
            "50": "oklch(98% .012 45)",
            "100": "oklch(95% .03 45)",
            "200": "oklch(90% .06 43)",
            "300": "oklch(83% .11 41)",
            "400": "oklch(74% .15 39)",
            "500": "oklch(67% .18 37)",
            "600": "oklch(61% .19 35)",
            "700": "oklch(52% .17 34)",
            "800": "oklch(44% .14 33)",
            "900": "oklch(36% .11 32)",
            "950": "oklch(25% .07 30)",
        },
        "font": {
            "subtle-light": "var(--color-base-500)",
            "subtle-dark": "var(--color-base-400)",
            "default-light": "var(--color-base-700)",
            "default-dark": "var(--color-base-300)",
            "important-light": "var(--color-base-900)",
            "important-dark": "var(--color-base-100)",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": "Portfolio",
                "separator": True,
                "collapsible": False,
                "items": [
                    {"title": "Dashboard", "icon": "dashboard", "link": reverse_lazy("admin:index")},
                    {"title": "Portfolio projects", "icon": "work", "link": reverse_lazy("admin:website_portfolioproject_changelist")},
                    {"title": "Technologies and tools", "icon": "layers", "link": reverse_lazy("admin:website_technology_changelist")},
                    {"title": "Experience", "icon": "work_history", "link": reverse_lazy("admin:website_experienceentry_changelist")},
                    {"title": "Certifications", "icon": "workspace_premium", "link": reverse_lazy("admin:website_certification_changelist")},
                    {"title": "Testimonials", "icon": "format_quote", "link": reverse_lazy("admin:website_testimonial_changelist")},
                    {"title": "Contact messages", "icon": "mail", "link": reverse_lazy("admin:website_contactmessage_changelist")},
                    {"title": "Portfolio settings", "icon": "settings", "link": reverse_lazy("admin:website_portfoliosettings_changelist")},
                ],
            },
            {
                "title": "Access",
                "separator": True,
                "collapsible": True,
                "items": [
                    {"title": "Users", "icon": "person", "link": reverse_lazy("admin:auth_user_changelist")},
                    {"title": "Groups", "icon": "group", "link": reverse_lazy("admin:auth_group_changelist")},
                ],
            },
        ],
    },
}

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

DATABASE_URL = os.environ.get("DATABASE_URL")
if DATABASE_URL:
    import dj_database_url

    DATABASES = {
        "default": dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=int(
                os.environ.get("DB_CONN_MAX_AGE", "0" if "VERCEL" in os.environ else "60")
            ),
            conn_health_checks=True,
        )
    }
    if "-pooler." in DATABASES["default"].get("HOST", ""):
        DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {
        "BACKEND": "cloudinary_storage.storage.MediaCloudinaryStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

RESEND_API_KEY = os.environ.get("RESEND_API_KEY", "")
RESEND_FROM_EMAIL = os.environ.get("RESEND_FROM_EMAIL", "")
CONTACT_NOTIFICATION_EMAIL = os.environ.get("CONTACT_NOTIFICATION_EMAIL", "")
RESEND_TIMEOUT_SECONDS = 5

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
