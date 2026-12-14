"""Vector retriever: TF-IDF embeddings (uni+bi-grams) + cosine similarity.

TF-IDF is used instead of neural embeddings so the project runs offline and
deterministically for a mentor. The Retriever interface is small, so a
sentence-transformer + vector DB can replace it (see docs/limitations.md).
"""
import re
from typing import List, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from .ingest import Chunk

_STOP = set("a an the of to in on for and or is are be do does can i my me we you it this that what how when who which with at by from as if any there their our your have has".split())


def normalize(text: str) -> List[str]:
    toks = re.findall(r"[a-z0-9@\.]+", text.lower())
    out = []
    for t in toks:
        t = t.strip(".")
        if not t or t in _STOP:
            continue
        if len(t) > 3 and t.endswith("s") and not t.endswith("ss"):
            t = t[:-1]  # light plural stemming
        out.append(t)
    return out


class Retriever:
    def __init__(self, chunks: List[Chunk], ngram=(1, 2)):
        self.chunks = chunks
        self.vec = TfidfVectorizer(analyzer=lambda s: self._analyze(s, ngram), sublinear_tf=True)
        # section heading + document title are indexed too (useful signal)
        self.matrix = self.vec.fit_transform(
            [f"{c.document} {c.section} {c.text}" for c in chunks]
        )

    @staticmethod
    def _analyze(text, ngram):
        toks = normalize(text)
        grams = list(toks)
        if ngram[1] >= 2:
            grams += [f"{a}_{b}" for a, b in zip(toks, toks[1:])]
        return grams

    def search(self, query: str, k: int = 3) -> List[Tuple[Chunk, float]]:
        q = self.vec.transform([query])
        sims = (self.matrix @ q.T).toarray().ravel()
        idx = np.argsort(-sims)[:k]
        return [(self.chunks[i], float(sims[i])) for i in idx]
