"""Find the chunks most relevant to a question.

Hybrid search:
1. TF-IDF on character n-grams ranks chunks. Character n-grams work well for
   Arabic because they match words even when prefixes change the word
   ("الإجازة" / "بالإجازة" / "وإجازة"), and need no embedding service, so
   search runs offline and costs nothing.
2. A keyword check (light Arabic stemming + stop words) filters out chunks
   that only look similar because of common letters. This stops the bot
   from answering questions that have nothing to do with the documents.
"""
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .arabic import keywords, normalize, shares_keyword
from .loader import Chunk


@dataclass
class Hit:
    chunk: Chunk
    score: float


class Retriever:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.chunk_keywords = [keywords(c.text) for c in chunks]
        self.vectorizer = TfidfVectorizer(
            preprocessor=normalize, analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True
        )
        self.matrix = self.vectorizer.fit_transform(c.text for c in chunks)

    def search(self, question: str, k: int = 3, min_score: float = 0.1) -> list[Hit]:
        """Return up to k relevant chunks, best first (empty list = nothing relevant)."""
        q_keywords = keywords(question)
        scores = cosine_similarity(self.vectorizer.transform([question]), self.matrix)[0]
        hits = []
        for i in scores.argsort()[::-1]:
            if scores[i] < min_score or len(hits) == k:
                break
            if shares_keyword(q_keywords, self.chunk_keywords[i]):
                hits.append(Hit(self.chunks[i], float(scores[i])))
        return hits
