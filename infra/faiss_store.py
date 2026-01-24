from dataclasses import dataclass
from typing import Iterable
import numpy as np
import faiss
from openai import OpenAI


@dataclass
class Doc:
    source: str
    content: str
    embedding: np.ndarray | None = None


class FaissIndex:
    def __init__(self, docs: Iterable[Doc], api_key: str):
        self.docs = list(docs)
        self.client = OpenAI(api_key=api_key)

        if not self.docs:
            self.index = None
            return
        self._ensure_embeddings()
        embeddings = np.vstack(
            [d.embedding for d in self.docs]
        ).astype("float32")
        faiss.normalize_L2(embeddings)
        dim = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dim)
        self.index.add(embeddings)

    def _ensure_embeddings(self) -> None:
        """Embed only documents that are missing embeddings."""
        docs_to_embed = [d for d in self.docs if d.embedding is None]

        if not docs_to_embed:
            return

        texts = [d.content for d in docs_to_embed]
        new_embeddings = self._embed(texts)

        for doc, emb in zip(docs_to_embed, new_embeddings):
            doc.embedding = emb

    def _embed(self, texts: list[str]) -> np.ndarray:
        res = self.client.embeddings.create(
            model="text-embedding-3-small",
            input=texts,
        )
        return np.array(
            [d.embedding for d in res.data],
            dtype="float32",
        )

    def search(self, query: str, k: int):
        if not self.index:
            return []

        q = self._embed([query])
        faiss.normalize_L2(q)
        scores, idxs = self.index.search(q, k)

        results = []
        for score, idx in zip(scores[0], idxs[0]):
            if idx >= 0:
                results.append((self.docs[idx], float(score)))
        return results
