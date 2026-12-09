"""Run database migrations during a Vercel build."""
import os
import subprocess
import sys


database_url = os.environ.get("DATABASE_URL_UNPOOLED")
if not os.environ.get("DATABASE_URL") or not database_url:
    raise SystemExit("Set both DATABASE_URL and DATABASE_URL_UNPOOLED in Vercel before deploying.")

os.environ["DATABASE_URL"] = database_url
subprocess.run([sys.executable, "manage.py", "migrate", "--noinput"], check=True)
