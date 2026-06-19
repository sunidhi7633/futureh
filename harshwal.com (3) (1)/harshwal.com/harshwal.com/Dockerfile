# syntax=docker/dockerfile:1.6
# ============================================================
# hcllp / harshwal.com production image
# ============================================================
FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DJANGO_ENV=prod

# System deps: build tools for psycopg2/Pillow at build time, plus
# libpq/libjpeg/zlib for runtime.
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        libpq-dev \
        libjpeg-dev \
        zlib1g-dev \
        curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first (better layer caching)
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy project source
COPY . .

# Collect static files into hcllp/staticfiles (whitenoise will serve from here)
RUN cd hcllp && DJANGO_ENV=prod SECRET_KEY=build-time-placeholder \
    ALLOWED_HOSTS=localhost CSRF_TRUSTED_ORIGINS=https://localhost \
    DB_NAME=x DB_USER=x DB_PASSWORD=x \
    python manage.py collectstatic --noinput || echo "collectstatic skipped"

# Run as non-root
RUN useradd --create-home --shell /bin/bash app && \
    chown -R app:app /app
USER app

WORKDIR /app/hcllp

EXPOSE 8000

# Healthcheck — hits Django; relies on app responding on /
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD curl -fsS http://127.0.0.1:8000/ || exit 1

CMD ["gunicorn", "hcllp.wsgi:application", "--config", "/app/gunicorn.conf.py"]
