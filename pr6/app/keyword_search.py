import re
from rank_bm25 import BM25Okapi

class KeywordSearch:
    def __init__(self, items):
        self.items = items
        self.tokens = [self.tokenize(x["text"]) for x in items]
        self.bm25 = BM25Okapi(self.tokens)

    @staticmethod
    def tokenize(text):
        return re.findall(r"[a-zA-Zа-яА-ЯіїєґІЇЄҐ0-9_-]+", text.lower())

    def search(self, query, top_k=5, filters=None):
        filters = filters or {}
        scores = self.bm25.get_scores(self.tokenize(query))
        candidates = []
        for i, score in enumerate(scores):
            meta = self.items[i].get("metadata", {})
            if all(not v or meta.get(k) == v for k, v in filters.items()):
                candidates.append((i, float(score)))
        candidates.sort(key=lambda x: x[1], reverse=True)
        return [{**self.items[i], "score": score} for i, score in candidates[:top_k]]
