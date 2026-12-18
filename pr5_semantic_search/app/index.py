import json
from pathlib import Path
import numpy as np

class VectorIndex:
    def __init__(self, folder="index"):
        self.folder = Path(folder)
        self.vectors = None
        self.items = []
        self.model_name = None

    def save(self, vectors, items, model_name):
        self.folder.mkdir(exist_ok=True)
        np.save(self.folder / "vectors.npy", vectors)
        (self.folder / "items.json").write_text(
            json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (self.folder / "meta.json").write_text(
            json.dumps({"model": model_name, "count": len(items)}, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

    def load(self):
        vectors_path = self.folder / "vectors.npy"
        items_path = self.folder / "items.json"
        meta_path = self.folder / "meta.json"
        if not (vectors_path.exists() and items_path.exists() and meta_path.exists()):
            return False
        self.vectors = np.load(vectors_path)
        self.items = json.loads(items_path.read_text(encoding="utf-8"))
        self.model_name = json.loads(meta_path.read_text(encoding="utf-8"))["model"]
        return True

    def search(self, query_vector, top_k=5, threshold=0.45, filters=None):
        if self.vectors is None:
            return []
        filters = filters or {}
        mask = []
        for item in self.items:
            ok = True
            for key, value in filters.items():
                if value and item.get("metadata", {}).get(key) != value:
                    ok = False
            mask.append(ok)
        scores = self.vectors @ query_vector
        ranked = sorted(
            [(i, float(scores[i])) for i in range(len(scores)) if mask[i] and scores[i] >= threshold],
            key=lambda x: x[1], reverse=True
        )[:top_k]
        return [{**self.items[i], "score": score} for i, score in ranked]
