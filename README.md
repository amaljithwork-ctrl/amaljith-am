# Amaljith Portfolio

Django portfolio site with a Django Unfold admin dashboard managing projects, technologies, experience entries, testimonials, contact enquiries, and resume upload.

## Local setup

Python 3.11 or newer is recommended.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. The Django Unfold admin dashboard is at `/admin/`.

The initial migration adds the confirmed Softzane Solutions experience entry. Its role and dates remain blank until confirmed. Projects and testimonials are not seeded with unverified or placeholder content; add and publish them in Django Admin when their details and permission are confirmed.

## Admin-managed content

- **Portfolio projects:** add a title, summary, preview image, technologies, optional live/source links, and publish status. The Portfolio page filters published projects by category and paginates them. Optional role, challenge, approach, and outcome fields power each project’s public case study page. Featured published projects appear on Home; drafts remain private.
- **Experience entries:** manage organization, role, dates, location, description, ordering, and visibility. Blank details stay hidden.
- **Testimonials:** add the approved quote and attribution, then publish it to show it on Home.
- **Contact messages:** submissions are stored in the admin inbox with notification delivery status. Staff can mark them read or replied.
- **Portfolio settings:** upload a public PDF resume, up to 10 MB. The Home page shows its download button only while a resume is uploaded and marked public.

## Resend configuration

Set these environment variables in the local shell or deployment environment. `.env.example` is a reference and is not loaded automatically by Django.

- `RESEND_API_KEY` — Resend API key
- `RESEND_FROM_EMAIL` — sender address on a domain configured with Resend
- `CONTACT_NOTIFICATION_EMAIL` — inbox that receives portfolio enquiries

The application saves a valid contact message before sending its notification. If Resend is not configured or temporarily fails, the message remains available in Django Admin and its delivery status records the issue. Email calls use a five-second timeout. The project has not sent a live email; configure these values and verify the sender domain before enabling production notifications.

## Files and deployment

Uploaded project images and resumes are stored under `MEDIA_ROOT` (`media/` locally). Django serves media files locally only when `DEBUG=true`. On Vercel and Render, the local filesystem is ephemeral; use object storage for uploaded images and resumes.

### Render deployment

Use these Render commands:

- **Build command:** `bash build.sh`
- **Start command:** `gunicorn config.wsgi:application`

The build script installs the dependencies, collects static files for WhiteNoise, and applies database migrations. Render can generate `DJANGO_SECRET_KEY` for you. Set `DJANGO_DEBUG` to `false`. The app accepts either the project-prefixed environment keys (`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`) or Render's common Django keys (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`). It also automatically adds Render's `RENDER_EXTERNAL_HOSTNAME` to Django's allowed hosts.

For Resend notifications, add `RESEND_API_KEY`, `RESEND_FROM_EMAIL`, and `CONTACT_NOTIFICATION_EMAIL` in Render's environment settings. Keep secrets out of the repository. The current database and uploaded files use local SQLite and filesystem storage; they are not durable on Render's ephemeral filesystem, so use persistent database and media storage before relying on production submissions or admin content.

### Vercel with Neon PostgreSQL

Vercel detects this Django project from `manage.py` and serves the configured ASGI application. No `vercel.json` rewrite or Gunicorn start command is needed. Vercel collects static files from `STATIC_ROOT`; `pyproject.toml` runs `vercel_build.py` to apply migrations using the direct database connection.

Create a Neon database and add these Vercel environment variables for Production (and Preview if you use it):

- `DATABASE_URL` — Neon pooled connection string for application requests
- `DATABASE_URL_UNPOOLED` — Neon direct connection string for migrations
- `DJANGO_SECRET_KEY` — generate a private random value
- `DJANGO_DEBUG` — `false`
- `RESEND_API_KEY`, `RESEND_FROM_EMAIL`, and `CONTACT_NOTIFICATION_EMAIL` — only if contact email notifications are enabled

Neon connection strings should include `sslmode=require`. Use a separate Neon branch/database for Preview deployments so preview migrations do not alter production data. Vercel's `VERCEL_URL` and production URL are added to `ALLOWED_HOSTS` automatically. The project uses SQLite locally when `DATABASE_URL` is unset, and switches to PostgreSQL when it is set.

To migrate existing local SQLite content, back up `db.sqlite3`, deploy once to create the PostgreSQL schema, then export/import data with Django's `dumpdata`/`loaddata` before adding or editing production content. Uploaded media files need a separate object storage migration.

## Checks

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test website
```
