from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from .config import *
from .embeddings import Embedder
from .index import VectorIndex
from .search import SearchService
from .llm import LLMService
from .pipeline import RAGPipeline
app=FastAPI(title='PR6 RAG Assistant')
templates=Jinja2Templates(directory='app/templates')
index=VectorIndex(); loaded=index.load(); embedder=Embedder(EMBEDDING_MODEL) if loaded else None; service=SearchService(index,embedder) if loaded else None
llm=None
try: llm=LLMService()
except Exception: llm=None
pipeline=RAGPipeline(service,llm) if loaded and llm else None
@app.get('/',response_class=HTMLResponse)
def home(request:Request): return templates.TemplateResponse('index.html',{'request':request,'ready':loaded,'llm_ready':llm is not None,'model':LLM_MODEL})
@app.get('/health')
def health(): return {'status':'ok' if pipeline else 'not_ready','index':loaded,'llm':llm is not None}
@app.get('/api/ask')
def ask(q:str,category:str='',product:str='',audience:str='customer',status:str='current'):
    if not q.strip(): return {'error':'Порожній запит.'}
    if not loaded: return {'error':'Індекс відсутній. Запустіть python build_index.py.'}
    if llm is None: return {'error':'LLM не налаштовано. Додайте GEMINI_API_KEY у .env.'}
    filters={'category':category,'product':product,'audience':audience,'status':status}
    try: return pipeline.run(q,filters)
    except Exception as e: return {'error':f'Помилка RAG: {e}'}
