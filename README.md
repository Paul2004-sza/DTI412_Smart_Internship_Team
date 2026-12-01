# InternDesk — Smart Internship Management System (DTI412 Lab 05)

Django 5 project covering **Parts 1–7** (custom user, session auth, RBAC, `.env` secrets, Git) and **Challenges A–D**.

## Quick start

```bash
# macOS / Linux
bash setup.sh
# Windows
setup.bat
```

The script creates the virtualenv, installs requirements, writes a `.env` with a fresh `SECRET_KEY`,
runs `makemigrations accounts internships` → `migrate` (custom user model first, as the lab requires),
loads demo data and starts the server at <http://127.0.0.1:8000>.

Manual steps: `python -m venv venv` → activate → `pip install -r requirements.txt` → `cp .env.example .env`
→ `python manage.py makemigrations accounts internships` → `python manage.py migrate`
→ `python manage.py createsuperuser` (or `seed_demo`) → `python manage.py runserver`.

## Demo accounts (`python manage.py seed_demo`, password `Demo@12345`)

| Username | Role | Try this |
|----------|------|----------|
| `demo_student1` | Student | See own requests, create/edit/withdraw, get 403 on `/lecturer/` |
| `demo_lecturer` | Lecturer | Review queue, approve/reject with feedback |
| `demo_admin` | Admin | Dashboard user controls, **Manage users** (change roles), `/admin/` |

Delete the demo users before any real deployment.

## Challenges

| Challenge | URL | Notes |
|-----------|-----|-------|
| A Profile | `/profile/` (+ `/profile/edit/`) | login required, shows role |
| B Registration | `/register/` | `UserCreationForm` subclass, student ID + faculty, auto-assigns **Student** group, live password-strength meter |
| C Dashboard | `/dashboard/` | Student: My Requests · Lecturer: Review Queue · Admin: User Controls |
| D Requests | `/requests/` | `InternshipRequest` model; Student creates; Lecturer approves/rejects; Admin manages (also in `/admin/` with bulk actions) |

## Security notes
- `SECRET_KEY` / `DEBUG` come from `.env` (ignored by Git; `.env.example` is committed).
- Roles are Django Groups; `role_required` decorator returns **403** for the wrong role. Superusers count as Admin.
- Logout is POST-only (CSRF protected); `next` redirects are validated; students can never read others' requests.
- Run the tests: `python manage.py test`

## Screenshots for submission
1. `runserver` running · 2. `/admin/` → Custom users table · 3. Login + dashboard · 4. `/lecturer/` as a student (403) · 5. GitHub repo with commit history.

## Publish to GitHub
```bash
git init && git status      # .env and venv/ must NOT appear
git add . && git commit -m "Lab 05: auth, RBAC, challenges A-D"
git remote add origin https://github.com/<your-username>/internship-system.git
git branch -M main && git push -u origin main
```
