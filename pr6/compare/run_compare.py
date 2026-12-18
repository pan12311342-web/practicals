import json, time
from pathlib import Path
from app.config import EMBEDDING_MODEL, TOP_K, SIMILARITY_THRESHOLD
from app.embeddings import Embedder
from app.index import VectorIndex
from app.search import SearchService

cases=json.loads(Path("compare/cases.json").read_text(encoding="utf-8"))
idx=VectorIndex()
if not idx.load():
    raise SystemExit("Спочатку python build_index.py")
service=SearchService(idx, Embedder(EMBEDDING_MODEL))
rows=[]
for c in cases:
    sem, sm=service.semantic(c["query"], TOP_K, SIMILARITY_THRESHOLD, {})
    key, km=service.keyword(c["query"], TOP_K, {})
    def pos(results):
        if not c["expected"]: return None
        for i,r in enumerate(results,1):
            if Path(r["source"]).stem == Path(c["expected"]).stem:
                return i
        return None
    rows.append({"query":c["query"],"expected":c["expected"],
                 "semantic_pos":pos(sem),"keyword_pos":pos(key),
                 "semantic_top_score":sem[0]["score"] if sem else None,
                 "keyword_top_score":key[0]["score"] if key else None,
                 "semantic_ms":sm,"keyword_ms":km})
Path("compare/results.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
for mode in ("semantic","keyword"):
    valid=[r for r in rows if r["expected"]]
    hit1=sum(r[mode+"_pos"]==1 for r in valid)/len(valid)
    hit3=sum(r[mode+"_pos"] is not None and r[mode+"_pos"]<=3 for r in valid)/len(valid)
    print(mode, "hit@1=",round(hit1,3),"hit@3=",round(hit3,3))
