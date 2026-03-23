# Project README for `nq_project`

## Project name
`nq_project` (Django + DRF + MySQL + MinIO + Docker)

## Overview
`nq_project` is a backend service for a clinical/lab client-report system:
- core Django app in main_site
- REST API via DRF (`/api/*`)
- auth + token and OTP `/api-token-auth/` + `/api/totp/*`
- MySQL storage (db container)
- object storage via MinIO (S3 API)
- static/media served in Docker with Nginx

Key models and endpoints:
- `client`, `report`, `sample`, `doctor-list`, `office`, `agent`, `occupation`, `moderation`, `activity`, etc.
- analytics endpoints: `count-per-day`, `top-offices`, `blood-test-stats`, etc.

---

## Tech stack

- Python 3.11+ (assumed, Django 4.1)
- Django 4.1
- Django REST Framework 3.13
- MySQL / MariaDB
- MinIO
- gunicorn
- nginx
- Docker + docker-compose
- `django-otp`, `django-moderation`, `django-modeltranslation`, `django-countries`, `qrcode`, etc.

---

## Repository layout

- docker-compose.yml (prod-like)
- docker-compose.dev.yml (dev with debugger)
- nq (Django project + app code)
- db (MySQL image config)
- nginx (proxy config)
- .env (env vars)
- backup scripts (db backup, etc)

---

## Quick start (Docker)

1. clone repo:
   - `git clone <repo> nq_project && cd nq_project`

2. configure .env
   - existing file includes:
     - `DEBUG`, `SECRET_KEY`
     - DB settings: `SQL_ENGINE`, `SQL_DATABASE`, `SQL_USER`, `SQL_PASSWORD`, `SQL_HOST`, `SQL_PORT`
     - MySQL root values
     - MinIO credentials: `MINIO_ROOT_USER`, `MINIO_ROOT_PASSWORD`

3. launch containers:
   - `docker compose up --build -d`
   - or dev mode: `docker compose -f docker-compose.dev.yml up --build -d`

4. check health:
   - web: `http://localhost:8000/api/choices/`
   - nginx: `http://localhost/api/choices/`
   - MinIO console: `http://localhost:9002` or `http://localhost:9001` (dev)
   - login using `MINIO_ROOT_USER` / `MINIO_ROOT_PASSWORD`

---

## Django management inside container

- run shell:
  - `docker compose exec web python manage.py shell`
- migrations:
  - `docker compose exec web python manage.py makemigrations`
  - `docker compose exec web python manage.py migrate`
- create superuser:
  - `docker compose exec web python manage.py createsuperuser`
- collect static:
  - `docker compose exec web python manage.py collectstatic --noinput`

---

## API endpoints

Base: `http://<host>/api/`

Authentication:
- `POST /api-token-auth/` (username/password → token)
- `POST /api/totp/create/`
- `POST /api/totp/login/<token>/`
- `POST /api/users/change-password/`
- `GET /api/choices/`

Resource routes (router-managed):
- `GET/POST/PUT/PATCH/DELETE /api/client/`
- `GET /api/client-by/`
- `GET /api/report/`
- `GET /api/report-issue/`
- `GET /api/sample/` (`ClientHeight`)
- `GET /api/activity/`, etc.

Statistic endpoints:
- `/api/count-per-day/`
- `/api/all-counts/`
- `/api/extra-counts/`
- `/api/active-notes/`
- `/api/top-offices/`
- `/api/reports-by-office/`
- `/api/blood-test-stats/`
- `/api/clients-by-place/`
- `/api/top-occupations/`

Admin:
- `http://localhost:8000/admin/`

---

## Local development (without containers)

If you need direct local environment:
1. create virtualenv
2. `pip install -r nq/requirements.txt`
3. set matching .env (or env vars)
4. `python manage.py migrate`
5. `python manage.py runserver`

> This repo is built around Docker; local non-Docker path is useful for fast iteration but requires MySQL + MinIO local setup.

---

## Testing

Minimal tests exist in:
- test_views_serializers.py

Run:
- `docker compose exec web python manage.py test`
or if local venv:
- `python manage.py test`

---

## Backup & maintenance scripts

- backup_db.sh
- add_to_cron.sh
- digital_ocean_saber_cleanup.sh

mysql-dump stores dumps such as `db_backup_2024-11-30.sql`.

---

## Extras

- Internationalization with `i18n_patterns`
- File/media store:
  - clients
  - passports
- Static: static

---

## Troubleshooting

- Nginx `502` → ensure `web` is healthy (`curl http://localhost:8000/api/choices/`)
- DB `access denied` → check .env MySQL creds + `SQL_HOST=db`.
- MinIO 403 → verify MinIO keys in .env and app config.
- static not shown → `collectstatic` + volume mount.

---

## Suggested improvements (optional)

- Add README.md section for open API docs (Swagger / redoc)
- Add `docker-compose.override.yml` for easy local overriding of env
- Add `env.example` with placeholder values for contributor onboarding
- Add unit/integration test coverage and CI / pre-commit hooks

---

