from django.apps import AppConfig


class ChatbotConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'chatbot'

    def ready(self):
        try:
            from .faq_processor import faq_processor

            # Ensure FAQ index is available even on fresh setup.
            faq_processor.ensure_index_ready()
        except Exception:
            return
