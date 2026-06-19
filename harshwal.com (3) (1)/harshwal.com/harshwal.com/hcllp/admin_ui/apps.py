from django.apps import AppConfig


class AdminUiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'admin_ui'

    def ready(self):
        from . import signals  # noqa: F401 — register lockout alert receiver
