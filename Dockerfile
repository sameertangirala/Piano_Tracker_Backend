# Base image: a small Debian Linux with Python 3.12 installed.
# Django 6 needs Python 3.12 or newer, and this matches the local .venv.
FROM python:3.12-slim

# PYTHONDONTWRITEBYTECODE: don't create .pyc files (not useful in a container).
# PYTHONUNBUFFERED: print logs immediately instead of buffering them,
# so they show up in `docker compose` output and in CloudWatch on AWS.
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# All following commands run inside /app in the container.
WORKDIR /app

# Copy only requirements.txt first and install packages.
# Docker caches each step, so when only the code changes,
# this slow pip install step is reused and rebuilds take seconds.
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the project code.
# Files listed in .dockerignore (.env, .venv, db.sqlite3, ...) are skipped.
COPY . .

# Gather all static files (Django admin CSS/JS) into staticfiles/ for WhiteNoise.
# settings.py requires DJANGO_SECRET_KEY, so pass a throwaway value for this
# one build step only. The real key is supplied when the container runs.
RUN DJANGO_SECRET_KEY=build-only python manage.py collectstatic --noinput

# Create a normal user and switch to it, so the app doesn't run as root.
# If someone breaks into the app, they get limited permissions.
RUN useradd --create-home appuser
USER appuser

# Documents that the app listens on port 8000 (the load balancer targets this port).
EXPOSE 8000

# Start the app with gunicorn, a production web server (runserver is for development only).
# --bind 0.0.0.0:8000  listen on all network interfaces, so traffic from outside the container reaches it
# --workers 3          handle 3 requests at the same time in each container
CMD ["gunicorn", "DjangoProject.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]
