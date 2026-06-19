"""Development settings — DEBUG on, sqlite, permissive hosts."""
from decouple import Csv, config

from .base import *  # noqa: F401,F403
from .base import BASE_DIR

DEBUG = True

# Dev allows everything by default; can be tightened via env
ALLOWED_HOSTS = config(
    "ALLOWED_HOSTS",
    default="*",
    cast=Csv(),
    
)

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


# DATABASES = {
#     "default": {
#         "ENGINE": "django.db.backends.postgresql",
#         "NAME": config("DB_NAME"),
#         "USER": config("DB_USER"),
#         "PASSWORD": config("DB_PASSWORD"),
#         "HOST": config("DB_HOST", default="localhost"),
#         "PORT": config("DB_PORT", default="5432"),
#     }
# }

# In dev, log to console (already set in base) — bump to DEBUG level
LOGGING["root"]["level"] = "DEBUG"  # type: ignore[name-defined]  # noqa: F405