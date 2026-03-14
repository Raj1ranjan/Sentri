from sentence_transformers import SentenceTransformer
import numpy as np


class DocumentStore:

    def __init__(self):

        self.model = SentenceTransformer("all-MiniLM-L6-v2")

        self.documents = []
        self.embeddings = []

    def add_document(self, name: str, text: str):

        chunks = self._chunk_text(text)

        for chunk in chunks:

            emb = self.model.encode(chunk)

            self.documents.append(
                {
                    "name": name,
                    "text": chunk
                }
            )

            self.embeddings.append(emb)

    def search(self, query: str, top_k=3):

        if not self.embeddings:
            return []

        query_emb = self.model.encode(query)

        scores = []

        for emb in self.embeddings:

            score = np.dot(query_emb, emb) / (
                np.linalg.norm(query_emb) * np.linalg.norm(emb)
            )

            scores.append(score)

        top_indices = np.argsort(scores)[-top_k:][::-1]

        results = []

        for i in top_indices:
            results.append(self.documents[i])

        return results

    def _chunk_text(self, text, size=500):

        words = text.split()

        chunks = []

        for i in range(0, len(words), size):
            chunk = " ".join(words[i:i + size])
            chunks.append(chunk)

        return chunks