@echo off
REM One-command setup for Windows:  setup.bat
python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt
if not exist .env (
  python -c "import secrets; print('SECRET_KEY=django-insecure-' + secrets.token_urlsafe(50))" > .env
  echo DEBUG=True>> .env
  echo Created .env with a fresh SECRET_KEY
)
python manage.py makemigrations accounts internships
python manage.py migrate
python manage.py seed_demo
echo Starting server at http://127.0.0.1:8000
python manage.py runserver
