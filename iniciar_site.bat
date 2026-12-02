@echo off
cd /d "%~dp0"
set DJANGO_ALLOWED_HOSTS=*
python manage.py runserver 0.0.0.0:8000
pause

