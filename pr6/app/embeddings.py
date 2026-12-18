from sentence_transformers import SentenceTransformer

class Embedder:
    def __init__(self, model_name):
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)

    def encode_documents(self, texts):
        texts = ["passage: " + t for t in texts]
        return self.model.encode(texts, normalize_embeddings=True)

    def encode_query(self, text):
        return self.model.encode(["query: " + text], normalize_embeddings=True)[0]
