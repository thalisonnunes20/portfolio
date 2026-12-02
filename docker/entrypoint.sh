#!/bin/sh
set -e

mkdir -p "$(dirname "${DJANGO_DB_PATH:-/app/data/db.sqlite3}")" \
         "${DJANGO_MEDIA_ROOT:-/app/media}" \
         "${DJANGO_LEGACY_VERSIONS_ROOT:-/app/legacy_versions}"

python manage.py migrate --noinput

if [ "${DJANGO_AUTO_IMPORT:-True}" = "True" ]; then
    python -c "
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from portfolio.models import Project
from django.core.management import call_command
if Project.objects.count() == 0 and os.path.exists('/app/projects.json'):
    call_command('import_portfolio')
"
fi

if [ -n "${DJANGO_SUPERUSER_USERNAME}" ] && [ -n "${DJANGO_SUPERUSER_PASSWORD}" ]; then
    python -c "
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()
username = os.environ['DJANGO_SUPERUSER_USERNAME']
if not User.objects.filter(username=username).exists():
    User.objects.create_superuser(
        username=username,
        email=os.environ.get('DJANGO_SUPERUSER_EMAIL', ''),
        password=os.environ['DJANGO_SUPERUSER_PASSWORD'],
    )
"
fi

chown -R www-data:www-data "$(dirname "${DJANGO_DB_PATH:-/app/data/db.sqlite3}")" \
                           "${DJANGO_MEDIA_ROOT:-/app/media}" 2>/dev/null || true
chmod -R u+rwX,g+rX,o+rX "${DJANGO_MEDIA_ROOT:-/app/media}" 2>/dev/null || true
chmod -R a+rX "${DJANGO_LEGACY_VERSIONS_ROOT:-/app/legacy_versions}" 2>/dev/null || true

gunicorn config.wsgi:application \
    --bind 127.0.0.1:8000 \
    --user www-data \
    --group www-data \
    --workers "${GUNICORN_WORKERS:-2}" \
    --threads "${GUNICORN_THREADS:-4}" \
    --timeout 120 \
    --access-logfile - \
    --error-logfile - &
GUNICORN_PID=$!

nginx -g "daemon off;" &
NGINX_PID=$!

cleanup() {
    kill -TERM "$GUNICORN_PID" "$NGINX_PID" 2>/dev/null || true
    wait "$GUNICORN_PID" "$NGINX_PID" 2>/dev/null || true
    exit 0
}

trap cleanup INT TERM

while kill -0 "$GUNICORN_PID" 2>/dev/null && kill -0 "$NGINX_PID" 2>/dev/null; do
    sleep 1
done

kill -TERM "$GUNICORN_PID" "$NGINX_PID" 2>/dev/null || true
wait "$GUNICORN_PID" "$NGINX_PID" 2>/dev/null || true
exit 1
