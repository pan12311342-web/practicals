import re, time
from .config import CONTEXT_TOKEN_BUDGET, RAG_K, SIMILARITY_THRESHOLD

class RAGSelector:
    def __init__(self, search_service): self.search_service=search_service
    def retrieve(self, query, filters=None):
        results, ms=self.search_service.semantic(query, max(RAG_K*2, 8), SIMILARITY_THRESHOLD, filters or {})
        return results, ms
    def select(self, results, audience='customer', max_fragments=RAG_K, budget=CONTEXT_TOKEN_BUDGET):
        selected=[]; used=0; seen_docs=set()
        for item in sorted(results,key=lambda x:x.get('score',0),reverse=True):
            meta=item.get('metadata',{})
            if meta.get('audience') not in ('customer','public',''):
                continue
            if meta.get('status') == 'archived':
                continue
            doc=meta.get('title',item.get('source',''))
            if doc in seen_docs and len(selected)>=max_fragments:
                continue
            text=item.get('text','')
            cost=max(1, len(text)//4)
            if selected and used+cost>budget:
                continue
            selected.append(item); seen_docs.add(doc); used+=cost
            if len(selected)>=max_fragments: break
        return selected, used
    def context(self, selected):
        blocks=[]
        for n,item in enumerate(selected,1):
            m=item.get('metadata',{})
            blocks.append(f"[{n}] {m.get('title','')} | розділ: {m.get('section','загальний')} | дата: {m.get('date','')}\n{item.get('text','')}")
        return '\n\n'.join(blocks)
