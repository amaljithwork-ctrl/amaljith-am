"""Settings for the portfolio foundation."""
import os
from pathlib import Path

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
    "jazzmin",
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

JAZZMIN_SETTINGS = {
    "site_title": "Amaljith Admin",
    "site_header": "Amaljith A M",
    "site_brand": "Amaljith A M",
    "welcome_sign": "Manage your portfolio content",
    "copyright": "Amaljith A M",
    "show_ui_builder": False,
    "navigation_expanded": True,
    "custom_css": "css/admin.css",
    "order_with_respect_to": [
        "website.portfolioproject",
        "website.technology",
        "website.experienceentry",
        "website.testimonial",
        "website.contactmessage",
        "website.portfoliosettings",
    ],
    "icons": {
        "website": "fas fa-id-card",
        "website.portfolioproject": "fas fa-briefcase",
        "website.technology": "fas fa-layer-group",
        "website.experienceentry": "fas fa-building",
        "website.testimonial": "fas fa-quote-right",
        "website.contactmessage": "fas fa-inbox",
        "website.portfoliosettings": "fas fa-file-pdf",
    },
}

JAZZMIN_UI_TWEAKS = {
    "theme": "flatly",
    "default_theme_mode": "light",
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
