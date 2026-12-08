"""Step 1 of RAG: find the parts of your notes that match a question.

Uses BM25, a classic search-engine formula. A chunk scores higher when it
contains the question's words, when those words are rare across the notes,
and when the chunk is short.
"""
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

STOP = set("a an and are as at be by can do does explain define describe for from give "
           "how i in is it me of on or that the their there this to use used using vs "
           "was what when where which who why will with you your between mean means".split())
SHORT = {"1nf": "first normal form", "2nf": "second normal form", "3nf": "third normal form",
         "bcnf": "boyce codd normal form", "fk": "foreign key", "pk": "primary key",
         "2pl": "two phase locking", "wal": "write ahead logging"}


@dataclass
class Chunk:
    source: str   # file name, plus the page number for PDFs
    text: str


def words(text):
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        for part in SHORT.get(w, w).split():
            if part not in STOP:
                out.append(stem(part))
    return out


def stem(w):
    """Crude stemming, so 'locks', 'locked' and 'locking' all match."""
    for end in ("ization", "ized", "izing", "ize", "ations", "ation", "ing", "ies", "ed", "es", "s"):
        if w.endswith(end) and len(w) - len(end) >= 4:
            return w[:-len(end)]
    return w


def split(text, source, size=130, overlap=30):
    """Cut text into chunks of about `size` words. Markdown splits at headings."""
    chunks = []
    for part in re.split(r"(?m)^(?=#{1,4} )", text):
        toks = part.split()
        for i in range(0, max(1, len(toks)), size - overlap):
            piece = toks[i:i + size]
            if piece and (i == 0 or len(piece) > overlap):
                chunks.append(Chunk(source, " ".join(piece).lstrip("# ")))
    return chunks


def load(folder):
    chunks = []
    for f in sorted(Path(folder).rglob("*")):
        if f.suffix.lower() in (".md", ".txt"):
            chunks += split(f.read_text("utf-8", errors="replace"), f.name)
        elif f.suffix.lower() == ".pdf":
            from pypdf import PdfReader
            for n, page in enumerate(PdfReader(f).pages, 1):
                text = page.extract_text() or ""
                if not text.strip():
                    print(f"Warning: {f.name} page {n} has no text (a scan?), skipped")
                chunks += split(text, f"{f.name}, page {n}")
    return chunks


class Index:
    def __init__(self, chunks, k1=1.5, b=0.75):
        self.chunks, self.k1, self.b = chunks, k1, b
        self.counts = [Counter(words(c.text)) for c in chunks]
        self.lens = [sum(c.values()) for c in self.counts]
        self.avg = sum(self.lens) / max(1, len(chunks))
        df = Counter(w for c in self.counts for w in c)
        n = len(chunks)
        self.idf = {w: math.log(1 + (n - d + .5) / (d + .5)) for w, d in df.items()}

    def search(self, question, top=3):
        """Returns [(score, chunk)], best first. Empty if the notes don't cover it."""
        q = set(words(question))
        # If most of the question's words never appear in the notes, say so
        # instead of returning a random chunk.
        if not q or sum(w in self.idf for w in q) / len(q) < 0.5:
            return []
        hits = []
        for chunk, count, length in zip(self.chunks, self.counts, self.lens):
            s = sum(self.idf[w] * count[w] * (self.k1 + 1) /
                    (count[w] + self.k1 * (1 - self.b + self.b * length / self.avg))
                    for w in q if w in count)
            if s > 0:
                hits.append((s, chunk))
        return sorted(hits, key=lambda h: -h[0])[:top]
