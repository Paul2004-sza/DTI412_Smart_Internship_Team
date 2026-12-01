#!/usr/bin/env bash
# One-command setup for macOS / Linux:  bash setup.sh
set -e
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
if [ ! -f .env ]; then
  python -c "import secrets; print('SECRET_KEY=django-insecure-' + secrets.token_urlsafe(50))" > .env
  echo "DEBUG=True" >> .env
  echo "Created .env with a fresh SECRET_KEY"
fi
python manage.py makemigrations accounts internships
python manage.py migrate
python manage.py seed_demo
echo "Starting server at http://127.0.0.1:8000  (Ctrl+C to stop)"
python manage.py runserver
