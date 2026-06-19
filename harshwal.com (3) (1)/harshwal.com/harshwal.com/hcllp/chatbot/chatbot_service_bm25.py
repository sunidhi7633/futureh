import re
import logging
import requests
import anthropic
from django.conf import settings

from .bm25_reader import pdf_search          # BM25 vectorless PDF
from .faq_processor import faq_processor     # FAQ fallback

logger = logging.getLogger(__name__)

# --------------- BASE URL -----------------
BASE_URL = "https://your-domain.com"
SERVICE_API_URL = f"{BASE_URL}/api/service-content/"

# --------------- CONTACT REGEX ------------
EMAIL_RE = re.compile(r'[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}')
PHONE_RE = re.compile(r'(\+?1?\s?)?(\(?\d{3}\)?[\s\-.]?\d{3}[\s\-.]?\d{4})')

def extract_contact(text: str):
    return {
        "email": EMAIL_RE.search(text).group(0) if EMAIL_RE.search(text) else "",
        "phone": PHONE_RE.search(text).group(0).strip() if PHONE_RE.search(text) else "",
    }

# --------------- SERVICE MAPPING ----------
SERVICE_KEYWORDS = {
    "audit": ["audit", "auditing", "single audit", "financial audit"],
    "tax": ["tax", "taxes", "tax return"],
    "accounting": ["accounting", "bookkeeping"],
    "consulting": ["consulting", "cfo", "advisory"],
    "cybersecurity": ["cybersecurity", "it audit"],
}

SERVICE_LINKS = {
    "audit": "- Financial Audit (/services/financial-audit/)",
    "tax": "- Tax Planning (/services/tax-planning/)",
    "accounting": "- Outsourced Accounting (/services/outsourced-accounting/)",
    "consulting": "- Virtual CFO (/services/virtual-cfo/)",
    "cybersecurity": "- Cyber Security (/services/cyber-security/)",
    "general": "- All services (/services/)\n- Contact (/contact/)",
}

# ---------------- WEBSITE FETCH (TRIMMED) ----------------
def fetch_live_service_content(service_key: str) -> str:
    try:
        res = requests.get(f"{SERVICE_API_URL}{service_key}/", timeout=4)
        if res.status_code == 200:
            content = res.json().get("content", "")
            return content[:800]    # trim for speed
        return ""
    except Exception as e:
        logger.error(f"Website error: {e}")
        return ""

# ------------------ MAIN CHATBOT -------------------------
class ChatbotService:
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = "claude-3-sonnet-20240229"     # FAST & SMART

    # ------------------------------------------------------
    # DETECT SERVICE TYPE
    # ------------------------------------------------------
    def _detect_service(self, msg: str) -> str:
        msg = msg.lower()
        scores = {s: 0 for s in SERVICE_KEYWORDS}
        for s, words in SERVICE_KEYWORDS.items():
            for w in words:
                if w in msg:
                    scores[s] += 1
        best = max(scores, key=scores.get)
        return best if scores[best] > 0 else "general"

    # ------------------------------------------------------
    # MAIN RESPONSE FUNCTION
    # ------------------------------------------------------
    def get_response(self, user_message, conversation_history=None, question_count=0):

        calendly = "https://calendly.com/adi-harshwal/30min"
        msg = user_message.lower().strip()

        # -------- GREETINGS ----------
        if msg.startswith(("hi", "hello", "hey", "good")):
            return (
                "Welcome to Harshwal & Company LLP 👋\n"
                "How can I assist you today?"
            )

        # -------- MEETING REQUEST ----
        if any(k in msg for k in ["meeting", "call", "book", "schedule"]):
            return f"📅 Book a call: {calendly}\n📧 info@harshwal.com"

        # -------- CONTACT CAPTURE ----
        contact = extract_contact(user_message)
        ack = ""
        if contact["email"] or contact["phone"]:
            ack = f"✔️ Saved: **{contact['email'] or contact['phone']}**\n\n"

        # ------------------------------------------------------
        # STEP 1 — PDF BM25 (top 2 for speed)
        # ------------------------------------------------------
        try:
            pdf_matches = pdf_search(user_message)
            pdf_context = "\n\n".join(pdf_matches[:2])
        except Exception:
            pdf_context = ""

        # -------- FAQ fallback if PDF very weak --------
        if not pdf_context:
            try:
                faq_processor.ensure_index_ready()
                faq_results = faq_processor.search_similar(user_message)
                pdf_context = "\n\n".join(faq_results[:1])
            except Exception:
                pdf_context = ""

        # ------------------------------------------------------
        # STEP 2 — Website content (trimmed)
        # ------------------------------------------------------
        service = self._detect_service(user_message)
        live_content = fetch_live_service_content(service)

        # ------------------ BUILD FINAL RAG CONTEXT --------------------
        context = f"""
PDF / FAQ MATCHES:
{pdf_context}

WEBSITE CONTENT:
{live_content}

RELEVANT LINKS:
{SERVICE_LINKS.get(service, SERVICE_LINKS["general"])}
"""

        # ------------------------------------------------------
        # STEP 3 — CALL CLAUDE (FAST)
        # ------------------------------------------------------
        answer = self._call_claude(
            user_message=user_message,
            context=context,
            history=conversation_history
        )

        return ack + answer + f"\n\n---\n📅 {calendly}\n📧 info@harshwal.com"

    # ------------------------------------------------------
    # CLAUDE CALL (OPTIMIZED FOR SPEED)
    # ------------------------------------------------------
    def _call_claude(self, user_message, context, history):

        system_prompt = """
You are the official assistant for Harshwal & Company LLP.
Use ONLY the information inside the provided context.
Use conversation memory. Do NOT invent new facts.
Keep responses SHORT, PROFESSIONAL, CLEAR.
"""

        messages = []

        # 🟢 Use last 6 messages only (fast)
        if history:
            for h in history[-6:]:
                messages.append({"role": h["role"], "content": h["content"]})

        # 🟢 Inject compact RAG context
        messages.append({"role": "assistant", "content": f"CONTEXT:\n{context}"})

        # 🟢 Latest user message
        messages.append({"role": "user", "content": user_message})

        # FAST — one API call only (no retries)
        try:
            res = self.client.messages.create(
                model=self.model,
                max_tokens=300,
                temperature=0.3,
                system=system_prompt,
                messages=messages,
            )
            return res.content[0].text
        except Exception as e:
            logger.error(f"Claude error: {e}")
            return "I’m having trouble at the moment, please try again."

chatbot_service = ChatbotService()