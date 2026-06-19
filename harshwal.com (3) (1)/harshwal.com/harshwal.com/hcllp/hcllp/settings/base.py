"""
Base Django settings for hcllp project. Common to dev and prod.

Environment-specific overrides live in dev.py and prod.py. The settings
package __init__ picks one based on DJANGO_ENV.
"""
from pathlib import Path
from decouple import Csv, config

# BASE_DIR points at hcllp/ (the Django project root that contains manage.py)
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# ------------------------------------------------------------------
# Core
# ------------------------------------------------------------------
SECRET_KEY = config("SECRET_KEY")
DEBUG = config("DEBUG", default=False, cast=bool)

ALLOWED_HOSTS = config(
    "ALLOWED_HOSTS",
    default="127.0.0.1,localhost",
    cast=Csv(),
)

CSRF_TRUSTED_ORIGINS = config(
    "CSRF_TRUSTED_ORIGINS",
    default="",
    cast=Csv(),
)

# ------------------------------------------------------------------
# Apps & middleware
# ------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
    "chatbot",
    "contact",
    "ckeditor",
    "ckeditor_uploader",
    "admin_ui",
    "industries",
    "careers",
    "team",
    "gsacontract",
    "dynamic_services",
    "footer",
    "axes",
]

AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",
    "django.contrib.auth.backends.ModelBackend",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "core.middleware.SimpleAuthMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "axes.middleware.AxesMiddleware",
]

ROOT_URLCONF = "hcllp.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.site_globals",
                "core.context_processors.rfp_form_context",
                "admin_ui.context_processors.admin_legacy_sidebar",
            ],
        },
    },
]

WSGI_APPLICATION = "hcllp.wsgi.application"
ASGI_APPLICATION = "hcllp.asgi.application"

# ------------------------------------------------------------------
# Auth
# ------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 12},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ------------------------------------------------------------------
# i18n
# ------------------------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

# ------------------------------------------------------------------
# Static & media
# ------------------------------------------------------------------
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ------------------------------------------------------------------
# Email
# ------------------------------------------------------------------
EMAIL_BACKEND = config(
    "EMAIL_BACKEND",
    default="django.core.mail.backends.smtp.EmailBackend",
)
EMAIL_HOST = config("EMAIL_HOST", default="smtp.gmail.com")
EMAIL_PORT = config("EMAIL_PORT", default=587, cast=int)
EMAIL_USE_TLS = config("EMAIL_USE_TLS", default=True, cast=bool)
EMAIL_TIMEOUT = config("EMAIL_TIMEOUT", default=15, cast=int)
EMAIL_HOST_USER = config("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = config("EMAIL_HOST_PASSWORD", default="")
DEFAULT_FROM_EMAIL = config(
    "DEFAULT_FROM_EMAIL",
    default=f"Harshwal & Company <{EMAIL_HOST_USER}>" if EMAIL_HOST_USER else "webmaster@localhost",
)

# ------------------------------------------------------------------
# Application-specific
# ------------------------------------------------------------------
RFP_ADMIN_EMAIL = config("RFP_ADMIN_EMAIL", default="")
SITE_URL = config("SITE_URL", default="http://127.0.0.1:8000")
ANTHROPIC_API_KEY = config("ANTHROPIC_API_KEY", default="")

CHATBOT_CALENDLY_URL = config(
    "CHATBOT_CALENDLY_URL",
    default="https://calendly.com/adi-harshwal/30min",
)
CHATBOT_CALENDLY_NUDGE_AFTER = config(
    "CHATBOT_CALENDLY_NUDGE_AFTER",
    default=7,
    cast=int,
)

ADMIN_URL_PREFIX = config("ADMIN_URL_PREFIX", default="admin-panel")
DJANGO_ADMIN_PREFIX = config("DJANGO_ADMIN_PREFIX", default="django-admin")
ADMIN_SITE_CLASS = "hcllp.admin.SecuredAdminSite"

# Number of trusted reverse proxies (e.g. nginx) in front of the app.
# Used to read the real client IP from X-Forwarded-For without trusting
# client-spoofable values. Set to 2 if you also sit behind Cloudflare, etc.
TRUSTED_PROXY_COUNT = config("TRUSTED_PROXY_COUNT", default=1, cast=int)

# ------------------------------------------------------------------
# Caches
# ------------------------------------------------------------------
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "hcllp-cache",
    }
}

# ------------------------------------------------------------------
# CKEditor
# ------------------------------------------------------------------
CKEDITOR_UPLOAD_PATH = "uploads/"
CKEDITOR_IMAGE_BACKEND = "pillow"

CKEDITOR_CONFIGS = {
    "default": {
        "toolbar": "Custom",
        "toolbar_Custom": [
            ["Bold", "Italic", "Underline"],
            ["Link", "Unlink"],
            ["RemoveFormat"],
            ["Source"],
        ],
        "width": "100%",
        "height": 200,
    },
    "news_body": {
        "toolbar": "Custom",
        "toolbar_Custom": [
            ["Format", "Bold", "Italic", "Underline", "Strike"],
            ["NumberedList", "BulletedList", "-", "Blockquote"],
            ["Link", "Unlink"],
            ["Image", "Table", "HorizontalRule"],
            ["RemoveFormat", "Source"],
        ],
        "width": "100%",
        "height": 360,
        "extraPlugins": ",".join(["uploadimage", "image2"]),
        "removePlugins": "elementspath",
    },
}

# ------------------------------------------------------------------
# Logging (overridden per environment)
# ------------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {"class": "logging.StreamHandler"},
    },
    "root": {"handlers": ["console"], "level": "INFO"},
}

# ------------------------------------------------------------------
# Admin OTP 2FA
# ------------------------------------------------------------------
ADMIN_OTP_TTL_SECONDS = config("ADMIN_OTP_TTL_SECONDS", default=300, cast=int)
ADMIN_OTP_MAX_ATTEMPTS = config("ADMIN_OTP_MAX_ATTEMPTS", default=3, cast=int)
ADMIN_OTP_RESEND_COOLDOWN = config("ADMIN_OTP_RESEND_COOLDOWN", default=30, cast=int)

# ------------------------------------------------------------------
# django-axes
# ------------------------------------------------------------------
AXES_FAILURE_LIMIT = config("AXES_FAILURE_LIMIT", default=5, cast=int)
AXES_COOLOFF_TIME = config("AXES_COOLOFF_TIME", default=1, cast=int)  # hours
AXES_LOCKOUT_PARAMETERS = ["ip_address", "username"]
AXES_RESET_ON_SUCCESS = True
AXES_LOCKOUT_TEMPLATE = "admin_panel/auth/locked_out.html"

# ------------------------------------------------------------------
# Always-on security hardening (safe in dev too)
# ------------------------------------------------------------------
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"

# Optional HTTPS hardening (forced on in prod.py; opt-in elsewhere)
SECURE_HTTPS = config("SECURE_HTTPS", default=False, cast=bool)
if SECURE_HTTPS:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True