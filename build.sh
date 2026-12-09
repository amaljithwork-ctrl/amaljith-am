#!/usr/bin/env bash
set -o errexit

python -m pip install -r requirements.txt
python manage.py collectstatic --noinput
if [[ -n "${DATABASE_URL_UNPOOLED:-}" ]]; then
  export DATABASE_URL="$DATABASE_URL_UNPOOLED"
fi
python manage.py migrate --noinput
