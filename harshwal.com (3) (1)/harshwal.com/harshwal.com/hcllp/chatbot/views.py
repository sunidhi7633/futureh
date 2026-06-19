import json
import logging

from django.conf import settings
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import render
from django.utils.crypto import get_random_string
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .chatbot_service import chatbot_service, extract_contact
from .faq_processor import faq_processor
from .models import ChatLead, ChatMessage, ChatSession


logger = logging.getLogger(__name__)


def _save_lead_and_notify(session, message, email, phone, service):
    """Save captured contact info and email HCLLP admin."""
    try:
        # avoid duplicate leads for same session + contact
        exists = ChatLead.objects.filter(
            session=session,
            email=email if email else None,
            phone=phone if phone else None,
        ).exists()
        if exists:
            return

        ChatLead.objects.create(
            session=session,
            email=email,
            phone=phone,
            service=service,
            message=message[:500],
        )
        logger.info('ChatLead saved: email=%s phone=%s service=%s', email, phone, service)

        admin_email = getattr(settings, 'RFP_ADMIN_EMAIL', '')
        if admin_email:
            contact_info = email or phone
            send_mail(
                subject=f'New Chatbot Lead — {contact_info}',
                message=(
                    f"A visitor shared their contact info in the chatbot.\n\n"
                    f"Email:   {email or '—'}\n"
                    f"Phone:   {phone or '—'}\n"
                    f"Service: {service or 'general'}\n\n"
                    f"Message:\n{message}"
                ),
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', admin_email),
                recipient_list=[admin_email],
                fail_silently=True,
            )
    except Exception as exc:
        logger.error('Lead save/notify failed: %s', exc)


def chat_widget(request):
    logger.info('chat_widget requested')
    return render(request, 'chatbot/widget.html')


@require_http_methods(["POST"])
@csrf_exempt
def send_message(request):
    try:
        data = json.loads(request.body)
        message = data.get('message', '')
        session_id = data.get('session_id')

        logger.info('send_message: session_id=%s message_len=%s', session_id, len(message or ''))

        if not message:
            return JsonResponse({'error': 'Message is required'}, status=400)

        page_context = data.get('page_context', '')[:500]

        if session_id:
            session, _ = ChatSession.objects.get_or_create(session_id=session_id)
        else:
            session_id = get_random_string(32)
            session = ChatSession.objects.create(session_id=session_id)

        logger.info('send_message: using session_id=%s', session.session_id)

        detected_service = chatbot_service._detect_service(message)
        ChatMessage.objects.create(
            session=session,
            role='user',
            content=message,
            detected_service=detected_service,
            page_context=page_context,
        )

        history = list(session.messages.all().values('role', 'content'))

        # Count how many user messages have been sent in this session (including this one)
        user_question_count = session.messages.filter(role='user').count()

        try:
            faq_hits = faq_processor.search_similar(message)
            logger.info('send_message: faq_hits=%s', len(faq_hits))
        except Exception as e:
            logger.warning('send_message: faq_search_failed=%s', str(e))
        bot_response = chatbot_service.get_response(message, history, question_count=user_question_count)

        logger.info('send_message: response_len=%s', len(bot_response or ''))

        ChatMessage.objects.create(session=session, role='assistant', content=bot_response)

        # ── Detect and save contact info if user shared email/phone ──────────
        contact = extract_contact(message)
        if contact['email'] or contact['phone']:
            service = chatbot_service._detect_service(message)
            _save_lead_and_notify(session, message, contact['email'], contact['phone'], service)

        return JsonResponse({'response': bot_response, 'session_id': session.session_id})

    except Exception as e:
        logger.exception('send_message failed')
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["POST"])
@csrf_exempt
def clear_session(request):
    try:
        data = json.loads(request.body)
        session_id = data.get('session_id')

        logger.info('clear_session: session_id=%s', session_id)

        if session_id:
            ChatSession.objects.filter(session_id=session_id).delete()

        return JsonResponse({'success': True})
    except Exception as e:
        logger.exception('clear_session failed')
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["POST"])
@csrf_exempt
def process_faq(request):
    try:
        data = json.loads(request.body) if request.body else {}
        pdf_path = data.get('pdf_path')
        if not pdf_path:
            pdf_path = str((faq_processor.default_pdf_path))

        logger.info('process_faq: pdf_path=%s', pdf_path)

        success = faq_processor.process_faq_pdf(pdf_path)
        return JsonResponse({
            'success': success,
            'pdf_path': pdf_path,
            'faq_count': len(faq_processor.faq_items),
        })
    except Exception as e:
        logger.exception('process_faq failed')
        return JsonResponse({'error': str(e)}, status=500)
