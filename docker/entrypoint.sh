#!/bin/sh
# web    — migratsiya + gunicorn
# worker — fon indekslash (DB navbatidan vazifalarni oladi)
set -e
cd /app/src

case "$1" in
  web)
    python manage.py migrate --noinput
    exec gunicorn config.wsgi:application -c /app/docker/gunicorn.conf.py
    ;;
  worker)
    # web migratsiyani tugatishini kutamiz (compose: depends_on healthy)
    exec python manage.py db_worker
    ;;
  *)
    exec "$@"
    ;;
esac
