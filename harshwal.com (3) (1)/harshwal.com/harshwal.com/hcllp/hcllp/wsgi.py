"""
WSGI config for hcllp project.

Defaults to the production settings — gunicorn / uwsgi should use this entry
point. Override via DJANGO_ENV=dev if you want dev settings under a WSGI
server for some reason.
"""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_ENV", "prod")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hcllp.settings")

application = get_wsgi_application()
