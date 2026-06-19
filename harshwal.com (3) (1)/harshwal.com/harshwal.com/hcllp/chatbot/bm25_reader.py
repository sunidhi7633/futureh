import os
import re
import math
import PyPDF2

PDF_PATH = os.path.join(os.path.dirname(__file__), "data", "HCLLP FAQs Content.pdf")


# ------------------------------------------------------
# CLEAN TEXT
# ------------------------------------------------------
def clean_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


# ------------------------------------------------------
# LOAD PDF & SPLIT INTO PARAGRAPHS
# ------------------------------------------------------
def load_pdf_paragraphs(pdf_path: str):
    paragraphs = []

    if not os.path.exists(pdf_path):
        print("PDF not found:", pdf_path)
        return []

    reader = PyPDF2.PdfReader(pdf_path)

    for page in reader.pages:
        raw = page.extract_text() or ""
        for block in raw.split("\n\n"):
            block = clean_text(block)
            if len(block) > 30:
                paragraphs.append(block)

    return paragraphs


# ------------------------------------------------------
# BUILD BM25 INDEX
# ------------------------------------------------------
class BM25:
    def __init__(self, documents):
        self.documents = [doc.lower().split() for doc in documents]
        self.doc_count = len(self.documents)
        self.avg_doc_len = sum(len(doc) for doc in self.documents) / max(1, self.doc_count)
        self.df = {}
        self.idf = {}

        for doc in self.documents:
            seen = set()
            for word in doc:
                if word not in seen:
                    self.df[word] = self.df.get(word, 0) + 1
                    seen.add(word)

        for word, freq in self.df.items():
            self.idf[word] = math.log(1 + (self.doc_count - freq + 0.5) / (freq + 0.5))

    def score(self, query, index):
        score = 0
        doc = self.documents[index]
        freq = {}

        for word in doc:
            freq[word] = freq.get(word, 0) + 1

        for q in query.split():
            q = q.lower()
            if q not in freq:
                continue
            tf = freq[q]

            score += self.idf.get(q, 0) * ((tf * 2.2) / (tf + 1.2 * (0.25 + 0.75 * (len(doc) / self.avg_doc_len))))

        return score

    def search(self, query, top_k=5):
        scores = []
        for i in range(self.doc_count):
            s = self.score(query, i)
            if s > 0:
                scores.append((s, i))

        scores.sort(reverse=True)
        return [i for _, i in scores[:top_k]]


# ------------------------------------------------------
# GLOBAL LOAD (Loads only once)
# ------------------------------------------------------
print("Loading BM25 PDF index...")
_PARAGRAPHS = load_pdf_paragraphs(PDF_PATH)
_BM25 = BM25(_PARAGRAPHS) if _PARAGRAPHS else None
print("PDF Loaded — paragraphs:", len(_PARAGRAPHS))


# ------------------------------------------------------
# MAIN SEARCH FUNCTION (used in chatbot)
# ------------------------------------------------------
def pdf_search(query: str):
    """
    Returns: list of matched paragraphs
    """
    if not _BM25:
        return []

    idxs = _BM25.search(query, top_k=5)
    return [_PARAGRAPHS[i] for i in idxs]