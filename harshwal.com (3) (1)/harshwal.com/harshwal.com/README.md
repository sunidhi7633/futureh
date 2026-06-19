# Harshwal & Company Website (`hcllp`)

Django 5 project powering harshwal.com.

## Repository layout

```
harshwal.com/
├── hcllp/                       # Django project root
│   ├── manage.py
│   ├── hcllp/                   # settings package + URL conf
│   │   ├── settings/
│   │   │   ├── base.py          # shared settings
│   │   │   ├── dev.py           # SQLite, DEBUG=True
│   │   │   └── prod.py          # Postgres, Redis, HTTPS
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   └── asgi.py
│   ├── core/                    # main app (home, services, blog, sample UI)
│   ├── admin_ui/                # custom admin panel with OTP 2FA
│   ├── chatbot/                 # Anthropic-backed FAQ chatbot
│   │   └── data/                # FAQ source PDFs
│   ├── contact/  careers/  team/  industries/  footer/
│   ├── gsacontract/  dynamic_services/  admin_panel/
│   ├── static/                  # source static assets
│   ├── templates/               # project-level templates
│   └── media/                   # user uploads (gitignored, mounted volume)
├── deploy/
│   └── nginx/
│       ├── hcllp.conf           # reverse proxy + TLS termination
│       └── certs/               # TLS cert + key (gitignored)
├── docs/
│   └── SECURITY_SETUP.md        # admin OTP / axes / HTTPS notes
├── Dockerfile
├── docker-compose.yml
├── gunicorn.conf.py
├── Procfile
├── requirements.txt
├── .env.example                 # copy to .env and fill in
├── .dockerignore
└── .gitignore
```

## Local development

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

Copy-Item .env.example .env       # then edit .env: at minimum set SECRET_KEY

$env:DJANGO_ENV = "dev"
cd hcllp
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Visit http://127.0.0.1:8000/.

## Production deployment (local company server, Docker)

1. Copy `.env.example` → `.env` on the server and fill in real values
   (especially `SECRET_KEY`, `DB_PASSWORD`, `ALLOWED_HOSTS`,
   `CSRF_TRUSTED_ORIGINS`, `EMAIL_*`, `ANTHROPIC_API_KEY`).
2. Drop a TLS cert + key at `deploy/nginx/certs/server.crt` and `server.key`.
   For local-only HTTPS, a self-signed cert is fine — see the `.gitkeep`
   note in that folder for the `openssl` one-liner.
3. Build and start everything:

   ```bash
   docker compose build
   docker compose up -d
   ```

   The `web` container runs `migrate` + `collectstatic` on every start,
   then launches gunicorn. nginx terminates TLS on :443 and proxies to
   gunicorn over the internal network.
4. Create an initial admin user once the stack is healthy:

   ```bash
   docker compose exec web python manage.py createsuperuser
   ```

## Production deployment (bare metal, systemd + Postgres + nginx)

If you prefer no Docker on the company server:

1. Install Python 3.12, PostgreSQL 16, Redis 7, and nginx.
2. Clone the repo to `/opt/harshwal.com`, create a venv, `pip install -r requirements.txt`.
3. Copy `.env.example` → `.env`, fill in values, ensure `DJANGO_ENV=prod`.
4. Run `python manage.py migrate` and `python manage.py collectstatic` once.
5. Run gunicorn under systemd:

   ```ini
   # /etc/systemd/system/hcllp.service
   [Unit]
   Description=hcllp gunicorn
   After=network.target postgresql.service redis.service

   [Service]
   User=hcllp
   WorkingDirectory=/opt/harshwal.com/hcllp
   EnvironmentFile=/opt/harshwal.com/.env
   ExecStart=/opt/harshwal.com/venv/bin/gunicorn hcllp.wsgi:application \
             --config /opt/harshwal.com/gunicorn.conf.py
   Restart=on-failure

   [Install]
   WantedBy=multi-user.target
   ```

6. Front it with the nginx config in `deploy/nginx/hcllp.conf` (adjust
   paths and `server_name`).

## Settings

`DJANGO_SETTINGS_MODULE` is always `hcllp.settings`. The package's
`__init__.py` picks dev or prod based on `DJANGO_ENV` (default `dev`).
WSGI / ASGI entry points default `DJANGO_ENV=prod`.

## Security

See [docs/SECURITY_SETUP.md](docs/SECURITY_SETUP.md) for OTP 2FA on the
admin panel, `django-axes` rate limiting, and HTTPS hardening notes.
