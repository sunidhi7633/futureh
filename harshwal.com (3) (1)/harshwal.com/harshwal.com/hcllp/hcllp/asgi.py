"""
ASGI config for hcllp project.

Defaults to production settings — async servers (daphne / uvicorn) use this.
"""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_ENV", "prod")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hcllp.settings")

application = get_asgi_application()
