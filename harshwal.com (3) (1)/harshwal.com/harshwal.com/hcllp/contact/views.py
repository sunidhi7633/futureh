import logging
import threading

from django.conf import settings as django_settings
from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.template.loader import render_to_string

from .forms import ContactForm
from .models import ContactPageSettings, OfficeLocation

_log = logging.getLogger(__name__)

_CALENDLY_URL = 'https://calendly.com/adi-harshwal/30min'


def _attach_visitor_session(request, submission):
    """Link the ContactSubmission to the VisitorSession for this browser session."""
    try:
        from core.models import VisitorSession
        session_key = request.session.session_key
        if not session_key:
            return
        vs = VisitorSession.objects.filter(session_key=session_key).first()
        if vs:
            submission.visitor_session = vs
            submission.save(update_fields=['visitor_session'])
            # Also backlink from session → submission (first conversion wins)
            if not vs.contact_id:
                VisitorSession.objects.filter(pk=vs.pk).update(contact=submission)
    except Exception:
        pass


def _send_emails_async(submission, page_settings):
    """Send admin notification + user reply in a background thread."""
    _send_notification(submission, page_settings)
    _send_reply(submission)


def contact_page(request):
    page_settings = ContactPageSettings.get_settings()

    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            submission = form.save()
            # Link this submission to the visitor's session journey
            _attach_visitor_session(request, submission)
            # Send both emails in the background so the redirect is instant
            threading.Thread(
                target=_send_emails_async,
                args=(submission, page_settings),
                daemon=True,
            ).start()
            messages.success(request, 'Thank you for reaching out! We will be in touch shortly.')
            return redirect('contact_page')
    else:
        form = ContactForm()

    offices = OfficeLocation.objects.filter(is_active=True).order_by('order', 'pk')

    return render(request, 'contact/contact.html', {
        'form': form,
        'page_settings': page_settings,
        'offices': offices,
    })


def _send_notification(submission, page_settings):
    recipient = page_settings.notification_email or django_settings.RFP_ADMIN_EMAIL
    subject   = f"New Contact Form Submission — {submission.full_name}"
    try:
        html_body = render_to_string('contact/email_notification.html', {'sub': submission})
        plain_body = (
            f"Name: {submission.full_name}\n"
            f"Job Title: {submission.job_title}\n"
            f"Entity: {submission.entity_name}\n"
            f"State: {submission.get_state_display()}\n"
            f"Postal Code: {submission.postal_code}\n"
            f"Email: {submission.email}\n"
            f"Phone: {submission.phone}\n\n"
            f"Message:\n{submission.message}"
        )
        send_mail(
            subject=subject,
            message=plain_body,
            from_email=django_settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
            html_message=html_body,
            fail_silently=False,
        )
    except Exception as exc:
        _log.error("Contact notification email failed: %s", exc)


def _send_reply(submission):
    """Send a confirmation email to the submitter, always including the Calendly meeting link."""
    subject = "Thank you for contacting Harshwal & Company LLP"

    plain_body = (
        f"Dear {submission.first_name},\n\n"
        f"Thank you for reaching out to Harshwal & Company LLP. "
        f"We have received your message and our team will be in touch within 24 hours.\n\n"
        f"In the meantime, you can book a free 15-minute consultation here:\n"
        f"{_CALENDLY_URL}\n\n"
        f"Best regards,\n"
        f"Harshwal & Company LLP\n"
        f"info@harshwal.com"
    )

    html_body = f"""
    <div style="font-family:Arial,sans-serif;max-width:600px;margin:0 auto;border:1px solid #e0e0e0;border-radius:8px;overflow:hidden;">
        <div style="background:linear-gradient(135deg,#1a472a,#0d2818);padding:24px;text-align:center;">
            <h2 style="color:white;margin:0;font-size:20px;">Harshwal &amp; Company LLP</h2>
            <p style="color:rgba(255,255,255,0.85);margin:6px 0 0;font-size:13px;">Certified Public Accountants &amp; Consultants</p>
        </div>
        <div style="padding:28px 32px;background:#ffffff;">
            <p style="font-size:15px;color:#333;">Dear <strong>{submission.first_name}</strong>,</p>
            <p style="font-size:14px;color:#555;line-height:1.7;">
                Thank you for contacting Harshwal &amp; Company LLP. We have received your message
                and our team will be in touch with you within <strong>24 hours</strong>.
            </p>
            <p style="font-size:14px;color:#555;line-height:1.7;">
                Would you like to speak with one of our experts sooner?
                Book a free  consultation at a time that suits you:
            </p>
            <div style="text-align:center;margin:24px 0;">
                <a href="{_CALENDLY_URL}"
                   style="background:#1a472a;color:white;padding:14px 32px;border-radius:6px;
                          text-decoration:none;font-size:15px;font-weight:600;display:inline-block;">
                    &#128197; Book a Free 15-Min Consultation
                </a>
            </div>
            <p style="font-size:13px;color:#888;text-align:center;margin-top:8px;">
                Or copy this link:<br>
                <a href="{_CALENDLY_URL}" style="color:#1a472a;">{_CALENDLY_URL}</a>
            </p>
            <hr style="border:none;border-top:1px solid #eee;margin:24px 0;">
            <p style="font-size:14px;color:#555;margin:0;">Best regards,</p>
            <p style="font-size:14px;color:#333;font-weight:600;margin:4px 0;">Harshwal &amp; Company LLP</p>
            <p style="font-size:13px;color:#888;margin:4px 0;">
                &#128231; <a href="mailto:info@harshwal.com" style="color:#1a472a;">info@harshwal.com</a>
            </p>
        </div>
    </div>
    """

    try:
        send_mail(
            subject=subject,
            message=plain_body,
            from_email=django_settings.DEFAULT_FROM_EMAIL,
            recipient_list=[submission.email],
            html_message=html_body,
            fail_silently=True,
        )
        _log.info("Reply email sent to %s", submission.email)
    except Exception as exc:
        _log.error("Contact reply email failed: %s", exc)
