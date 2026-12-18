from pathlib import Path
from app.config import EMBEDDING_MODEL, CHUNK_SIZE, CHUNK_OVERLAP
from app.chunking import parse_document, chunk_text
from app.embeddings import Embedder
from app.index import VectorIndex
items=[]
for path in sorted(Path('docs').glob('*.md')):
    meta,body=parse_document(path.read_text(encoding='utf-8'))
    for n,chunk in enumerate(chunk_text(body,CHUNK_SIZE,CHUNK_OVERLAP)):
        items.append({'id':f'{path.stem}-{n+1}','source':str(path).replace('\\','/'),'text':chunk,'metadata':meta,'chunk':n+1})
print('Фрагментів:',len(items))
embedder=Embedder(EMBEDDING_MODEL)
vectors=embedder.encode_documents([f"{x['metadata'].get('title','')}\n{x['metadata'].get('category','')}\n{x['text']}" for x in items])
VectorIndex().save(vectors,items,EMBEDDING_MODEL)
print('Індекс збережено в index/')
