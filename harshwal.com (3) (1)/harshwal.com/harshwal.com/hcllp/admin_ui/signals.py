import logging

from axes.signals import user_locked_out
from django.conf import settings
from django.core.mail import send_mail
from django.dispatch import receiver

logger = logging.getLogger(__name__)


@receiver(user_locked_out)
def on_admin_lockout(sender, request, username, ip_address, **kwargs):
    alert_email = getattr(settings, 'RFP_ADMIN_EMAIL', None) or getattr(settings, 'EMAIL_HOST_USER', None)
    if not alert_email:
        logger.warning("Lockout alert: no alert email configured. username=%s ip=%s", username, ip_address)
        return

    subject = "[HCLLP Security] Admin login locked out"
    body = (
        f"A login lockout was triggered on the HCLLP admin panel.\n\n"
        f"  Username : {username or '(unknown)'}\n"
        f"  IP       : {ip_address or '(unknown)'}\n"
        f"  Action   : Access blocked for {getattr(settings, 'AXES_COOLOFF_TIME', 1)} hour(s)\n\n"
        f"If this was not you, consider resetting the lockout:\n"
        f"  python manage.py axes_reset\n\n"
        f"This is an automated security alert."
    )
    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', None),
            recipient_list=[alert_email],
            fail_silently=True,
        )
        logger.warning("Lockout alert sent to %s. username=%s ip=%s", alert_email, username, ip_address)
    except Exception:
        logger.exception("Failed to send lockout alert email.")
