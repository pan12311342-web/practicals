import time
from .keyword_search import KeywordSearch

class SearchService:
    def __init__(self, index, embedder):
        self.index = index
        self.embedder = embedder
        self.keyword = KeywordSearch(index.items)

    def semantic(self, query, top_k, threshold, filters):
        start = time.perf_counter()
        q = self.embedder.encode_query(query)
        results = self.index.search(q, top_k, threshold, filters)
        return results, round((time.perf_counter()-start)*1000, 2)

    def keyword(self, query, top_k, filters):
        start = time.perf_counter()
        results = self.keyword.search(query, top_k, filters)
        return results, round((time.perf_counter()-start)*1000, 2)
