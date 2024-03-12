# Saber Labs reports

This project contains the codebase for Saber Labs reports.

## Overview

This project consists of:

- `nq` - The Django project containing the backend code.
- `nginx_vue` - The Vue.js frontend code.
- Static assets located in `nq/static` such as JavaScript, CSS, and images.

### Backend

The backend is a Django project named `nq`. It contains:

- Django app code located in `nq/app/`.
- Models defined in `nq/app/models.py`.
- Views in `nq/app/views.py`.
- URLs defined in `nq/app/urls.py`.
- Admin customizations in `nq/app/admin.py`.
- Relevant settings can be found in `nq/settings.py`.

### Frontend

The Vue.js frontend code is located in `nginx_vue/nq_vue_client`. It was created using Vue CLI. Main components are
located in `src/components/`.

## Local Development

To run the project locally:

1. Create a virtualenv and install requirements from `requirements.txt`.
2. Run the Django dev server: `python manage.py runserver`
3. In a separate terminal, start the Vue dev server: `npm run serve`

The backend runs at http://localhost:8000 and the frontend at http://localhost:8080.

## Deployment

The app is configured to be deployed using Nginx + Gunicorn.

Static assets need to be compiled for production:

```bash
npm run build
```

And the Django server started using Gunicorn:

```bash
gunicorn nq.wsgi:application --bind 0.0.0.0:8000
```
