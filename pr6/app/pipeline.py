import re, time
from .schema import AssistantResponse
from .config import RAG_K, CONTEXT_TOKEN_BUDGET, SIMILARITY_THRESHOLD
class RAGPipeline:
    def __init__(self, search, llm): self.search=search; self.llm=llm
    def run(self, question, filters=None):
        if not question.strip(): raise ValueError('Порожній запит.')
        results, search_ms=self.search.semantic(question, max(RAG_K*2,8), SIMILARITY_THRESHOLD, filters or {})
        selected=[]; used=0
        for x in results:
            m=x.get('metadata',{})
            if m.get('audience') not in ('customer','public',''): continue
            if m.get('status')=='archived': continue
            cost=max(1,len(x.get('text',''))//4)
            if selected and used+cost>CONTEXT_TOKEN_BUDGET: continue
            selected.append(x); used+=cost
            if len(selected)>=RAG_K: break
        if not selected:
            return {'response':AssistantResponse(answer='У базі знань немає інформації для відповіді на це питання.',source_numbers=[],found=False,topic='other'),'sources':[],'seen_fragments':[],'search_ms':search_ms,'generation_ms':0,'usage':{'prompt_tokens':0,'completion_tokens':0},'context_tokens':0}
        blocks=[]
        for i,x in enumerate(selected,1):
            m=x.get('metadata',{})
            blocks.append(f"[{i}] {m.get('title','')} | розділ: {m.get('section','загальний')} | дата: {m.get('date','')}\n{x.get('text','')}")
        context='\n\n'.join(blocks)
        data, gen_ms, usage=self.llm.answer(question,context)
        refs=[]
        valid=[]
        for n in data.get('source_numbers',[]):
            if 1<=n<=len(selected) and n not in valid: valid.append(n)
        found=bool(data.get('found')) and bool(valid)
        if not found and data.get('found'):
            data['answer']='У базі знань немає достатньо підтвердженої інформації для цієї відповіді.'
        response=AssistantResponse(answer=data.get('answer',''),source_numbers=valid,found=found,topic=data.get('topic','other'))
        sources=[]
        for n in valid:
            m=selected[n-1].get('metadata',{})
            sources.append({'number':n,'document':m.get('title',''),'section':m.get('section','загальний'),'date':m.get('date',''),'text':selected[n-1].get('text','')})
        return {'response':response,'sources':sources,'seen_fragments':selected,'search_ms':search_ms,'generation_ms':gen_ms,'usage':usage,'context_tokens':used}
