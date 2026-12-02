"""Recuperação lexical BM25 (sem dependências externas)."""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter

from .loader import Chunk

_STOP = {
    "a", "o", "as", "os", "de", "da", "do", "das", "dos", "e", "em", "um", "uma",
    "que", "se", "na", "no", "nas", "nos", "por", "para", "com", "eu", "pode",
    "posso", "ao", "é", "ou", "como", "qual", "quando", "the", "of", "is", "a",
}


def tokenize(text: str) -> list[str]:
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return [t for t in re.findall(r"\w+", text) if t not in _STOP]


class BM25Retriever:
    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75):
        self.chunks = chunks
        self.k1, self.b = k1, b
        self.docs = [Counter(tokenize(f"{c.section} {c.text}")) for c in chunks]
        self.lens = [sum(d.values()) for d in self.docs]
        self.avg = (sum(self.lens) / len(self.lens)) if self.lens else 0.0
        df: Counter[str] = Counter()
        for d in self.docs:
            df.update(d.keys())
        n = len(chunks)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def search(self, query: str, k: int = 4) -> list[tuple[Chunk, float]]:
        q = tokenize(query)
        scored = []
        for i, doc in enumerate(self.docs):
            s = 0.0
            for t in q:
                f = doc.get(t, 0)
                if not f:
                    continue
                norm = 1 - self.b + self.b * self.lens[i] / (self.avg or 1)
                s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * norm)
            if s > 0:
                scored.append((self.chunks[i], s))
        return sorted(scored, key=lambda x: x[1], reverse=True)[:k]
