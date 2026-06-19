import os
import pickle
from django.conf import settings
import logging
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)


STOP_WORDS = {
    "what", "how", "can", "do", "does", "is", "are", "the", "a", "an", "to", "for", "of", "with",
    "about", "and", "or", "in", "on", "at", "from", "we", "you", "your", "our", "i", "me",
    "it", "this", "that", "these", "those", "please", "need", "want", "looking",
}

IMPORTANT_KEYWORDS = {
    "services", "service", "audit", "audits", "tax", "taxes", "consulting", "advisory",
    "nonprofit", "government", "tribal", "ihbg", "nahasda", "cafr", "single", "uniform", "guidance",
    "401k", "payroll", "fqhcs", "fdd", "investment", "vc", "grant",
}

QUERY_SYNONYMS = {
    "service": {"services", "offering", "offerings", "solution", "solutions"},
    "services": {"service", "offering", "offerings", "solution", "solutions"},
    "audit": {"audits", "single-audit", "assurance", "compliance"},
    "audits": {"audit", "single-audit", "assurance", "compliance"},
    "tax": {"taxes", "filing", "returns", "irs"},
    "consulting": {"advisory", "advisor", "advice"},
    "quote": {"pricing", "price", "cost", "estimate"},
    "payroll": {"bookkeeping", "accounting"},
    "nahasda": {"housing", "tribal", "native", "ihbg"},
}


@dataclass(frozen=True)
class FAQItem:
    faq_id: int
    question: str
    answer: str
    tags: list[str]

    @property
    def full_text(self) -> str:
        tags = " ".join(self.tags) if self.tags else ""
        return f"FAQ {self.faq_id}: {self.question}\n{tags}\n{self.answer}".strip()


class FAQProcessor:
    def __init__(self):
        # Backwards compatible: still expose `faq_chunks` as list[str]
        self.faq_chunks: list[str] = []
        self.faq_items: list[FAQItem] = []
        self.vector_store_path = os.path.join(settings.BASE_DIR, 'chatbot_data', 'faq_index.pkl')
        self.default_pdf_path = os.path.join(settings.BASE_DIR, 'chatbot', 'data', 'HCLLP FAQs Content.pdf')
        
    def process_faq_pdf(self, pdf_path):
        """Process FAQ PDF"""
        try:
            print(f"Processing PDF from: {pdf_path}")
            
            text = self._read_pdf_text(pdf_path)
            items = self._extract_faq_items(text)
            if not items:
                raise ValueError("No FAQs detected in PDF text")

            self.faq_items = items
            self.faq_chunks = [item.full_text for item in items]
            
            # Save to disk
            os.makedirs(os.path.dirname(self.vector_store_path), exist_ok=True)
            with open(self.vector_store_path, 'wb') as f:
                pickle.dump({
                    'version': 2,
                    'items': [item.__dict__ for item in self.faq_items],
                    'chunks': self.faq_chunks,
                }, f)
            
            print(f"Successfully processed {len(self.faq_chunks)} FAQ entries")
            return True
            
        except Exception as e:
            print(f"Error processing PDF: {e}")
            logger.error(f"Error processing PDF: {e}")
            return False
    
    def load_vector_store(self):
        """Load existing vector store"""
        try:
            if os.path.exists(self.vector_store_path):
                with open(self.vector_store_path, 'rb') as f:
                    data = pickle.load(f)
                    self.faq_chunks = data.get('chunks', []) or []
                    items_raw = data.get('items') or []
                    self.faq_items = []
                    for raw in items_raw:
                        try:
                            self.faq_items.append(
                                FAQItem(
                                    faq_id=int(raw.get("faq_id")),
                                    question=str(raw.get("question") or "").strip(),
                                    answer=str(raw.get("answer") or "").strip(),
                                    tags=list(raw.get("tags") or []),
                                )
                            )
                        except Exception:
                            continue
                print(f"Loaded {len(self.faq_chunks)} chunks from vector store")
                return True
        except Exception as e:
            logger.error(f"Error loading vector store: {e}")
        return False

    def ensure_index_ready(self) -> bool:
        """
        Make sure FAQ index exists in memory.
        - load from pickle first
        - if empty, rebuild from default FAQ PDF when present
        """
        if self.faq_items or self.faq_chunks:
            return True

        if self.load_vector_store() and (self.faq_items or self.faq_chunks):
            return True

        pdf_path = getattr(settings, "FAQ_PDF_PATH", "") or self.default_pdf_path
        if os.path.exists(pdf_path):
            logger.info("FAQ index missing; rebuilding from PDF: %s", pdf_path)
            return self.process_faq_pdf(pdf_path)

        logger.warning("FAQ index missing and FAQ PDF not found: %s", pdf_path)
        return False
    
    def search_similar(self, query, top_k=3):
        """
        Robust search:
        - Works for full questions and one-word queries.
        - Uses token overlap + important keyword boosts + fuzzy similarity.
        Returns list[str] chunks (backwards compatible).
        """
        if not self.faq_chunks and not self.faq_items:
            logger.warning("FAQ chunks are empty")
            return []
        
        try:
            query_norm = self._normalize_text(query)
            q_tokens = self._expand_query_tokens(self._tokens(query_norm))
            q_counter = Counter(q_tokens)

            scored: list[tuple[float, str]] = []

            # Prefer structured FAQ items when available (question gets extra weight)
            if self.faq_items:
                for item in self.faq_items:
                    score = self._score_item(query_norm, q_counter, item)
                    if score > 0:
                        scored.append((score, item.full_text))
            else:
                for chunk in self.faq_chunks:
                    score = self._score_chunk(query_norm, q_counter, chunk)
                    if score > 0:
                        scored.append((score, chunk))
            
            # Sort by score and return top_k
            scored.sort(key=lambda x: x[0], reverse=True)
            results = [chunk for score, chunk in scored[:top_k]]
            
            logger.info(f"Found {len(results)} relevant chunks for query: {query}")
            return results
            
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []

    def best_match(self, query: str) -> tuple[FAQItem | None, float]:
        """Return (best_item, score). Useful for direct-answer fallback."""
        if not self.faq_items:
            return (None, 0.0)
        query_norm = self._normalize_text(query)
        q_counter = Counter(self._expand_query_tokens(self._tokens(query_norm)))
        best_item: FAQItem | None = None
        best_score = 0.0
        for item in self.faq_items:
            score = self._score_item(query_norm, q_counter, item)
            if score > best_score:
                best_score = score
                best_item = item
        return (best_item, best_score)

    def _read_pdf_text(self, pdf_path: str) -> str:
        """
        Extract PDF text using `pypdf` when available.
        """
        try:
            from pypdf import PdfReader  # type: ignore
        except Exception as e:
            raise RuntimeError(
                "PDF extraction requires `pypdf`. Install it with: pip install pypdf"
            ) from e

        try:
            reader = PdfReader(pdf_path)
            texts: list[str] = []
            for page in reader.pages:
                try:
                    texts.append(page.extract_text() or "")
                except Exception:
                    continue
            return "\n".join(texts)
        except Exception as e:
            raise RuntimeError(f"Could not extract text from PDF: {e}") from e

    def _extract_faq_items(self, text: str) -> list[FAQItem]:
        """
        Extract FAQs from the PDF text dump.
        Expected pattern: "FAQ <number> <question>" then optional tags like "[HCLLP] [Trending: ...]"
        then an answer paragraph until next "FAQ <number>".
        """
        cleaned = self._normalize_pdf_text(text)
        # Split by FAQ headers while keeping the header lines.
        parts = re.split(r"(?m)^(FAQ)\s+(\d+)\s+", cleaned)
        if len(parts) < 4:
            return []

        items: list[FAQItem] = []
        # parts: [preamble, "FAQ", "1", "Question...\nAnswer...", "FAQ","2",...]
        i = 1
        while i + 2 < len(parts):
            label = parts[i]
            faq_id_str = parts[i + 1]
            body = parts[i + 2]
            i += 3
            if label != "FAQ":
                continue
            try:
                faq_id = int(faq_id_str)
            except Exception:
                continue

            body = body.strip()
            if not body:
                continue

            # First line(s) until a tag line or until a blank line is question
            # Example: "What services does ... provide, and how can I get started?\n[HCLLP] [Trending: ...]\nAnswer..."
            lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
            if not lines:
                continue

            tags: list[str] = []

            # Question can wrap across multiple lines until a tag line starts.
            q_lines: list[str] = []
            idx = 0
            while idx < len(lines):
                if lines[idx].startswith("[") and "]" in lines[idx]:
                    break
                q_lines.append(lines[idx])
                idx += 1
            question = " ".join(q_lines).strip()

            # Detect explicit tag line(s) like "[HCLLP] [Trending: ...]"
            while idx < len(lines) and lines[idx].startswith("[") and "]" in lines[idx]:
                tags.extend(self._parse_tags(lines[idx]))
                idx += 1

            answer_lines = lines[idx:]

            answer = " ".join(answer_lines).strip()
            if not answer:
                continue

            items.append(FAQItem(faq_id=faq_id, question=question, answer=answer, tags=tags))

        return items

    def _parse_tags(self, tag_line: str) -> list[str]:
        # Pull tokens inside [...] and also "Trending: X"
        tags: list[str] = []
        for m in re.finditer(r"\[([^\]]+)\]", tag_line):
            val = m.group(1).strip()
            if not val:
                continue
            tags.append(val)
            if ":" in val:
                # "Trending: General Services" -> add both words
                right = val.split(":", 1)[1].strip()
                if right:
                    tags.append(right)
        # Normalize tags to lowercase keywords
        out: list[str] = []
        for t in tags:
            out.extend(self._tokens(self._normalize_text(t)))
        # de-dupe
        return sorted(set(out))

    def _normalize_pdf_text(self, text: str) -> str:
        # Normalize uncommon unicode chars early (smart quotes, em dashes, etc.)
        t = unicodedata.normalize("NFKC", text or "")
        # Remove page markers like "-- 1 of 12 --"
        t = re.sub(r"(?m)^--\s*\d+\s*of\s*\d+\s*--\s*$", "", t)
        # Join hyphenated line breaks like "W-\n2" -> "W-2"
        t = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1-\2", t)
        # Normalize newlines and spacing
        t = t.replace("\r\n", "\n").replace("\r", "\n")
        t = re.sub(r"[ \t]+", " ", t)
        return t

    def _normalize_text(self, text: str) -> str:
        t = unicodedata.normalize("NFKC", (text or "")).strip().lower()
        t = re.sub(r"[^a-z0-9+\- ]+", " ", t)
        t = re.sub(r"\s+", " ", t).strip()
        return t

    def _tokens(self, normalized_text: str) -> list[str]:
        if not normalized_text:
            return []
        toks = []
        for w in normalized_text.split():
            if w in STOP_WORDS:
                continue
            if len(w) <= 1:
                continue
            # naive singularize: services -> service
            if w.endswith("s") and len(w) > 3:
                w2 = w[:-1]
                toks.append(w2)
            toks.append(w)
        return toks

    def _expand_query_tokens(self, tokens: list[str]) -> list[str]:
        """
        Expand user-query tokens with FAQ domain synonyms to improve one-word recall.
        """
        expanded = list(tokens)
        for token in tokens:
            for syn in QUERY_SYNONYMS.get(token, set()):
                expanded.append(syn)
        return expanded

    def _fuzzy_ratio(self, a: str, b: str) -> float:
        if not a or not b:
            return 0.0
        return SequenceMatcher(None, a, b).ratio()

    def _score_item(self, query_norm: str, q_counter: Counter, item: FAQItem) -> float:
        q_tokens = set(q_counter.keys())
        q = query_norm
        question_norm = self._normalize_text(item.question)
        answer_norm = self._normalize_text(item.answer)
        tags_norm = " ".join(item.tags or [])

        # Token overlap in question is strongest, then answer.
        question_tokens = set(self._tokens(question_norm))
        answer_tokens = set(self._tokens(answer_norm))
        tag_tokens = set(self._tokens(tags_norm))

        overlap_q = len(q_tokens & question_tokens)
        overlap_a = len(q_tokens & answer_tokens)
        overlap_t = len(q_tokens & tag_tokens)

        # Important keyword boost (works well for one-word queries)
        important_hits = len(q_tokens & IMPORTANT_KEYWORDS)

        phrase_boost = 0.0
        if q and (q in question_norm or q in answer_norm):
            phrase_boost = 30.0

        fuzzy_boost = 20.0 * self._fuzzy_ratio(q, question_norm)
        fuzzy_boost += 8.0 * self._fuzzy_ratio(q, answer_norm[:250])

        score = (
            overlap_q * 18.0
            + overlap_a * 8.0
            + overlap_t * 10.0
            + important_hits * 10.0
            + phrase_boost
            + fuzzy_boost
        )

        # If query is super short (1 word), require at least some evidence
        if len(q_tokens) <= 1 and score < 18:
            return 0.0
        return score

    def _score_chunk(self, query_norm: str, q_counter: Counter, chunk: str) -> float:
        chunk_norm = self._normalize_text(chunk)
        q_tokens = set(q_counter.keys())
        c_tokens = set(self._tokens(chunk_norm))
        overlap = len(q_tokens & c_tokens)
        phrase = 20.0 if query_norm and query_norm in chunk_norm else 0.0
        fuzzy = 15.0 * self._fuzzy_ratio(query_norm, chunk_norm[:250])
        important_hits = len(q_tokens & IMPORTANT_KEYWORDS)
        score = overlap * 10.0 + phrase + fuzzy + important_hits * 8.0
        if len(q_tokens) <= 1 and score < 16:
            return 0.0
        return score

# Create global instance
faq_processor = FAQProcessor()

# Try to load existing vector store
try:
    faq_processor.load_vector_store()
except Exception as e:
    logger.warning(f"Could not load vector store: {e}")