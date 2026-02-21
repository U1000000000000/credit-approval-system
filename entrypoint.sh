#!/bin/sh
python manage.py migrate
python manage.py ingest_data &
gunicorn core.wsgi:application --bind 0.0.0.0:8000
