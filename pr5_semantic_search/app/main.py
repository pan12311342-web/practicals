from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from .config import EMBEDDING_MODEL, TOP_K, SIMILARITY_THRESHOLD
from .embeddings import Embedder
from .index import VectorIndex
from .search import SearchService

app = FastAPI(title="PR5 Semantic Search")
templates = Jinja2Templates(directory="app/templates")

index = VectorIndex()
loaded = index.load()
embedder = Embedder(EMBEDDING_MODEL) if loaded else None
service = SearchService(index, embedder) if loaded else None

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request, "ready": loaded, "model": EMBEDDING_MODEL
    })

@app.get("/api/search")
def search(q: str, top_k: int = TOP_K, threshold: float = SIMILARITY_THRESHOLD,
           category: str = "", product: str = "", audience: str = "", status: str = ""):
    if not q.strip():
        return {"error": "Порожній запит."}
    if not loaded:
        return {"error": "Індекс відсутній. Спочатку запустіть build_index.py."}
    if top_k < 1 or top_k > 20:
        return {"error": "top_k має бути від 1 до 20."}
    filters = {"category": category, "product": product, "audience": audience, "status": status}
    semantic, semantic_ms = service.semantic(q, top_k, threshold, filters)
    keyword, keyword_ms = service.keyword(q, top_k, filters)
    return {
        "semantic": semantic, "keyword": keyword,
        "semantic_ms": semantic_ms, "keyword_ms": keyword_ms
    }

@app.get("/health")
def health():
    return {"status": "ok" if loaded else "no_index"}
