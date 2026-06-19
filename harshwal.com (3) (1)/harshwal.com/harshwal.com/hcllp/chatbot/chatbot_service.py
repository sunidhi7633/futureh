import re
import anthropic
from django.conf import settings
from .faq_processor import faq_processor
import logging
import hashlib
import time
from functools import lru_cache

logger = logging.getLogger(__name__)

# ── Regex to detect email and phone in user message ──────────────────────────
_EMAIL_RE = re.compile(r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}')
_PHONE_RE = re.compile(r'(\+?1?\s?)?(\(?\d{3}\)?[\s\-.]?\d{3}[\s\-.]?\d{4})')


def extract_contact(text: str) -> dict:
    email = _EMAIL_RE.search(text)
    phone = _PHONE_RE.search(text)
    return {
        'email': email.group(0) if email else '',
        'phone': phone.group(0).strip() if phone else '',
    }

# ── Service detection keywords ────────────────────────────────────────────────
_SERVICE_KEYWORDS = {
    'audit': [
        'audit', 'auditing', 'auditor', 'assurance', 'single audit',
        'financial audit', 'government audit', 'nonprofit audit', 'tribal audit',
        'casino audit', 'employee benefit', 'it security audit', 'internal audit',
        'uniform guidance', 'a-133', 'yellow book', 'gaas', 'pcaob',
    ],
    'tax': [
        'tax', 'taxes', 'taxation', 'irs', 'filing', 'tax return', 'tax planning',
        '1099', 'w-2', 'w2', '990', 'nonprofit tax', 'business tax', 'personal tax',
        'state tax', 'local tax', 'international tax', 'tax compliance',
        'tax preparation', 'tax strategy', 'deduction', 'refund',
    ],
    'accounting': [
        'accounting', 'accountant', 'bookkeeping', 'bookkeeper', 'payroll',
        'general ledger', 'accounts payable', 'accounts receivable', 'gl',
        'financial statements', 'balance sheet', 'income statement',
        'outsourced accounting', 'month end', 'year end', 'reconciliation',
    ],
    'consulting': [
        'consulting', 'consultant', 'advisory', 'advisor', 'virtual cfo',
        'cfo', 'controller', 'virtual controller', 'indirect cost',
        'accounting software', 'sage intacct', 'sylogist', 'erp',
        'business strategy', 'process improvement', 'virtual bookkeeping',
    ],
    'advertising': [
        'advertising', 'advertisement', 'ads', 'ad campaign', 'marketing',
        'digital marketing', 'branding', 'brand', 'promotion', 'media',
        'outreach', 'campaign', 'social media', 'seo', 'content marketing',
        'lead generation', 'email marketing', 'market strategy',
    ],
    'cybersecurity': [
        'cybersecurity', 'cyber security', 'it audit', 'penetration testing',
        'pentest', 'network security', 'cloud security', 'disaster recovery',
        'encryption', 'web vulnerabilities', 'user education', 'it consulting',
        'information system', 'data breach', 'vulnerability', 'firewall',
    ],
}

_SERVICE_CONTEXT = {
    'audit': (
        "FOCUS — AUDIT & ASSURANCE:\n"
        "• Financial Statement Audits (GAAS)\n"
        "• Single Audits / Uniform Guidance\n"
        "• Government & Tribal Audits (Yellow Book)\n"
        "• Casino Audit Services\n"
        "• Employee Benefit Plan Audits\n"
        "• IT Security Audits\n"
        "• Internal Audit & Outsourced Audit Support\n"
        "Clients: nonprofits, tribal nations, government agencies, healthcare, gaming.\n"
    ),
    'tax': (
        "FOCUS — TAX SERVICES:\n"
        "• Business & Corporate Tax\n"
        "• Personal / Individual Tax Returns\n"
        "• Nonprofit Tax — Form 990\n"
        "• International Tax\n"
        "• State & Local Tax (SALT)\n"
        "• Tax Planning & Strategy\n"
        "• Outsourced Tax Preparation for CPA firms\n"
    ),
    'accounting': (
        "FOCUS — ACCOUNTING & BOOKKEEPING:\n"
        "• Outsourced Accounting & Bookkeeping\n"
        "• Payroll Services\n"
        "• Accounts Payable & Receivable\n"
        "• General Ledger Reconstruction\n"
        "• Month-end and Year-end close\n"
        "• Accounting Software Implementation (Sage Intacct, Sylogist)\n"
    ),
    'consulting': (
        "FOCUS — BUSINESS CONSULTING:\n"
        "• Virtual CFO (fractional CFO)\n"
        "• Virtual Financial Controller\n"
        "• Indirect Cost Rate consulting\n"
        "• Accounting Software Implementation\n"
        "• Sage Intacct & Sylogist ERP implementation\n"
    ),
    'advertising': (
        "FOCUS — ADVERTISING & MARKETING ADVISORY:\n"
        "• Brand Strategy & Identity\n"
        "• Digital Marketing (SEO, PPC, social media)\n"
        "• Content Marketing\n"
        "• Lead generation for professional services\n"
    ),
    'cybersecurity': (
        "FOCUS — CYBERSECURITY & IT AUDIT:\n"
        "• Penetration Testing\n"
        "• Web Vulnerability Assessments\n"
        "• Cloud Security Assessment\n"
        "• Disaster Recovery planning\n"
        "• IT Security Audit\n"
    ),
    'general': "Provide a helpful overview of HCLLP services and ask which area the user needs.\n",
}

_SERVICE_LINKS = {
    'audit': (
        "AUDIT PAGES:\n"
        "- [Financial Audit](/services/financial-audit/)\n"
        "- [Government Audit](/services/government-audit/)\n"
        "- [Employee Benefit Plan Audit](/services/employee-benefit-plan-audit/)\n"
        "- [IT Security Audit](/services/it-security-audit/)\n"
        "- [Internal Audit](/services/internal-audit/)\n"
    ),
    'tax': (
        "TAX PAGES:\n"
        "- [Tax Planning](/services/tax-planning/)\n"
        "- [Business Tax](/services/business-personal-tax/)\n"
        "- [Nonprofit Tax 990](/services/not-for-profit-tax-990/)\n"
        "- [International Tax](/services/international-tax/)\n"
        "- [Tax Preparation](/services/tax-preparation/)\n"
    ),
    'accounting': (
        "ACCOUNTING PAGES:\n"
        "- [Outsourced Accounting](/services/outsourced-accounting/)\n"
        "- [Bookkeeping](/services/outsourced-bookkeeping/)\n"
        "- [Payroll Services](/services/payroll-services/)\n"
        "- [Financial Accounting](/services/financial-accounting/)\n"
    ),
    'consulting': (
        "CONSULTING PAGES:\n"
        "- [Virtual CFO](/services/virtual-cfo/)\n"
        "- [Virtual Controller](/services/virtual-financial-controller/)\n"
        "- [Accounting Software](/services/accounting-software-implementation/)\n"
    ),
    'advertising': (
        "PAGES:\n"
        "- [Services](/services/)\n"
        "- [Contact](/contact/)\n"
    ),
    'cybersecurity': (
        "CYBERSECURITY PAGES:\n"
        "- [Cyber Security](/services/cyber-security/)\n"
        "- [Penetration Testing](/services/penetration-testing/)\n"
        "- [Cloud Security](/services/cloud-security/)\n"
        "- [Disaster Recovery](/services/disaster-recovery/)\n"
    ),
    'general': (
        "MAIN PAGES:\n"
        "- [All Services](/services/)\n"
        "- [About HCLLP](/about/)\n"
        "- [Contact Us](/contact/)\n"
    ),
}

_ESCALATION_TRIGGERS = [
    'real person', 'real human', 'human agent', 'live agent', 'live support',
    'talk to someone', 'speak to someone', 'speak to a human', 'talk to a human',
    'not helpful', 'not useful', 'useless', 'frustrated', 'escalate', 'supervisor',
    'manager', 'i give up', 'forget it', 'never mind', 'representative',
]

# ── Simple in-memory response cache (avoids re-calling Claude for same Q) ────
_response_cache: dict = {}
_CACHE_MAX_SIZE = 200
_CACHE_TTL_SECONDS = 3600  # 1 hour


def _cache_key(user_message: str, service: str) -> str:
    raw = f"{service}::{user_message.lower().strip()}"
    return hashlib.md5(raw.encode()).hexdigest()


def _get_cached(key: str):
    entry = _response_cache.get(key)
    if entry and (time.time() - entry['ts']) < _CACHE_TTL_SECONDS:
        return entry['value']
    return None


def _set_cached(key: str, value: str):
    if len(_response_cache) >= _CACHE_MAX_SIZE:
        # evict oldest entry
        oldest = min(_response_cache, key=lambda k: _response_cache[k]['ts'])
        del _response_cache[oldest]
    _response_cache[key] = {'value': value, 'ts': time.time()}


class ChatbotService:
    def __init__(self):
        try:
            api_key = getattr(settings, "ANTHROPIC_API_KEY", "") or ""
            self.client = anthropic.Anthropic(api_key=api_key) if api_key else None
            logger.info("Claude client initialized")
        except Exception as e:
            logger.error("Failed to initialize Claude client: %s", e)
            self.client = None

        # Default to the latest Opus model. Override via ANTHROPIC_MODEL in
        # Django settings (e.g. "claude-haiku-4-5" for a cheaper/faster option,
        # or "claude-sonnet-4-6" for a balance).
        self.model = getattr(settings, "ANTHROPIC_MODEL", "claude-opus-4-8")

        # ── FIX 2: Build index once at startup, not per request ───────────────
        try:
            faq_processor.ensure_index_ready()
            logger.info("FAQ index ready at startup")
        except Exception as e:
            logger.warning("FAQ index not ready at startup: %s", e)

    # ── detect service from user message ──────────────────────────────────────
    def _detect_service(self, text: str) -> str:
        low = text.lower()
        scores = {s: sum(1 for kw in kws if kw in low)
                  for s, kws in _SERVICE_KEYWORDS.items()}
        best = max(scores, key=lambda s: scores[s])
        return best if scores[best] > 0 else 'general'

    # ── public entry point ────────────────────────────────────────────────────
    def get_response(self, user_message, conversation_history=None, question_count: int = 0):
        calendly_url = getattr(settings, "CHATBOT_CALENDLY_URL", "https://calendly.com/adi-harshwal/30min")

        msg_lower = user_message.lower().strip()
        msg_clean = msg_lower.rstrip('!.,?')

        # ── 1. Greetings (instant — no Claude call) ───────────────────────────
        greetings = {
            'hello', 'hi', 'hey', 'good morning', 'good afternoon',
            'good evening', 'hi there', 'hello there', 'greetings', 'howdy',
            'good day', 'sup',
        }
        if msg_clean in greetings or any(msg_clean.startswith(g + ' ') for g in greetings):
            return (
                "Welcome to Harshwal & Company LLP! 👋\n\n"
                "I'm your HCLLP Assistant. I can help you with:\n"
                "• Audit & Assurance\n"
                "• Tax Compliance & Planning\n"
                "• Accounting & Bookkeeping\n"
                "• Business Consulting\n"
                "• Advertising & Marketing Advisory\n"
                "• Cybersecurity & IT Audit\n\n"
                "How can I help you today?"
            )

        # ── 2. Off-topic (instant) ────────────────────────────────────────────
        off_topic = {
            'joke', 'funny', 'movie', 'song', 'game', 'weather', 'sports',
            'cricket', 'football', 'recipe', 'food', 'travel', 'dating',
        }
        if any(kw in msg_lower for kw in off_topic):
            return (
                "I'm here to help with HCLLP's professional services — Audit, Tax, "
                "Accounting, Consulting, Advertising, or Cybersecurity.\n\n"
                f"📅 To speak with our team directly: {calendly_url}"
            )

        # ── 3. Booking request (instant) ──────────────────────────────────────
        booking_phrases = {
            'book a meeting', 'schedule a meeting', 'book an appointment',
            'book a call', 'schedule a call', 'book a consultation',
            'free consultation', 'meeting link', 'booking link', 'calendly',
            'how do i book', 'how to book', 'need a meeting',
        }
        if any(phrase in msg_lower for phrase in booking_phrases):
            return (
                "I'd love to connect you with our team! 🎯\n\n"
                f"📅 **Book your free consultation:**\n{calendly_url}\n\n"
                "📧 **Email:** info@harshwal.com\n\n"
                "Our team typically responds within 24 hours."
            )

        # ── 4. Escalation (instant) ───────────────────────────────────────────
        if any(t in msg_lower for t in _ESCALATION_TRIGGERS):
            return (
                "I'm sorry — let me connect you with our team directly. 🤝\n\n"
                "📧 **Email:** info@harshwal.com\n"
                f"📅 **Book a call:** {calendly_url}\n\n"
                "Our team responds within 2 business hours."
            )

        # ── 5. Contact info shared (instant ack) ──────────────────────────────
        contact = extract_contact(user_message)
        ack = ""
        if contact['email'] or contact['phone']:
            contact_str = contact['email'] or contact['phone']
            ack = f"✅ **Thank you!** We've noted **{contact_str}** and our team will reach out within 24 hours.\n\n"

        # ── 6. Detect service ─────────────────────────────────────────────────
        service = self._detect_service(user_message)

        # ── 7. Check cache first — skip Claude entirely if cached ─────────────
        cache_key = _cache_key(user_message, service)
        cached = _get_cached(cache_key)
        if cached and not ack:
            # Don't cache responses that include personal contact ack
            logger.info("Cache hit for key=%s", cache_key[:8])
            return cached + (
                f"\n\n---\n"
                f"📅 **Want to speak with our team?**\n"
                f"👉 **Book a free consultation:** {calendly_url}\n"
                f"📧 **Email:** info@harshwal.com"
            )

        # ── 8. FAQ search (fast vector lookup) ───────────────────────────────
        faq_context = ""
        try:
            relevant_faqs = faq_processor.search_similar(user_message)
            faq_context = "\n\n".join(relevant_faqs[:2]) if relevant_faqs else ""
        except Exception as e:
            logger.error("FAQ search error: %s", e)

        # ── 9. Call Claude ────────────────────────────────────────────────────
        claude_reply = self._call_claude(
            user_message, faq_context, conversation_history, service
        )

        # Cache the raw Claude reply (without the booking footer)
        if not ack:
            _set_cached(cache_key, claude_reply)

        reply = (
            ack + claude_reply +
            f"\n\n---\n"
            f"📅 **Want to speak with our team?**\n"
            f"👉 **Book a free consultation:** {calendly_url}\n"
            f"📧 **Email:** info@harshwal.com"
        )
        return reply

    # ── call Claude ───────────────────────────────────────────────────────────
    def _call_claude(self, user_message: str, context: str,
                     history: list = None, service: str = 'general') -> str:

        service_detail = _SERVICE_CONTEXT.get(service, _SERVICE_CONTEXT['general'])
        service_links  = _SERVICE_LINKS.get(service, _SERVICE_LINKS['general'])

        faq_section = (
            f"RELEVANT FAQ:\n{context}"
            if context else
            "No FAQ match. Use SERVICE DETAILS only."
        )

        # ── FIX 3: Shorter, tighter system prompt = fewer tokens = faster ─────
        system_prompt = (
            "You are a helpful assistant for Harshwal & Company LLP (HCLLP), "
            "a CPA and consulting firm. Sound like a knowledgeable team member, not a bot.\n\n"
            f"{service_detail}\n"
            f"{service_links}\n"
            f"{faq_section}\n\n"
            "RULES:\n"
            "- Use ONLY info from FAQ and SERVICE DETAILS above. Never invent facts.\n"
            "- For pricing/quotes: say it depends on scope, ask for email/phone.\n"
            "- For complex compliance questions: answer what you know, then ask for contact.\n"
            "- Off-topic: politely redirect to HCLLP services.\n"
            "- NEVER include booking links, Calendly URLs, or info@harshwal.com — added automatically.\n"
            "- Keep replies to 3–5 sentences or a short bullet list. Be concise.\n"
        )

        # ── FIX 4: Limit history to last 4 turns only (reduces token count) ───
        messages = []
        if history:
            recent = [m for m in history[:-1] if m.get('role') in ('user', 'assistant')]
            for msg in recent[-4:]:   # only last 4 messages
                content = str(msg.get('content', '')).strip()[:300]  # trim long messages
                if content:
                    messages.append({'role': msg['role'], 'content': content})

        messages.append({'role': 'user', 'content': user_message})

        if not self.client:
            logger.warning(
                "Chatbot is serving fallback replies: ANTHROPIC_API_KEY is not "
                "set, so Claude is never called. Set it in the environment."
            )
            return self._fallback(context)

        try:
            t0 = time.time()
            response = self.client.messages.create(
                model=self.model,
                max_tokens=400,       # 400 tokens is plenty for a chat reply
                # NOTE: no `temperature` — the current models (Opus 4.8 / 4.7,
                # Sonnet 4.6) reject it with a 400. Steer tone via the prompt.
                system=system_prompt,
                messages=messages,
            )
            elapsed = time.time() - t0
            logger.info("Claude response in %.2fs (model=%s)", elapsed, self.model)
            return response.content[0].text

        # Specific Anthropic errors first, so a broken setup is obvious in logs.
        except anthropic.AuthenticationError:
            logger.error("Claude AUTH error (401): ANTHROPIC_API_KEY is missing or invalid.")
            return self._fallback(context)
        except anthropic.NotFoundError:
            logger.error("Claude MODEL error (404): model %r not found — check ANTHROPIC_MODEL.", self.model)
            return self._fallback(context)
        except anthropic.RateLimitError:
            logger.warning("Claude RATE LIMIT (429): quota exceeded — slow down or raise the plan limit.")
            return self._fallback(context)
        except anthropic.APIConnectionError as e:
            logger.error("Claude CONNECTION error (network/DNS/timeout): %s", e)
            return self._fallback(context)
        except anthropic.APIStatusError as e:
            logger.error("Claude API error (HTTP %s): %s", getattr(e, "status_code", "?"), e)
            return self._fallback(context)
        except Exception:
            logger.exception("Unexpected Claude error")
            return self._fallback(context)

    def _fallback(self, context: str = "") -> str:
        if context:
            first_line = context.split('\n')[0]
            return f"{first_line}\n\nFor more details, our team will be happy to help."
        return (
            "I'm having a technical issue right now. Please contact us at "
            "**info@harshwal.com** and we'll respond within 24 hours."
        )


chatbot_service = ChatbotService()