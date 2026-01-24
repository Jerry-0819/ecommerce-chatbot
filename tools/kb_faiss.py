from pathlib import Path
from core.config import settings
from infra.file_store import FileStore
from infra.faiss_store import Doc, FaissIndex

_index = None


def _get_index():
    global _index
    if _index is None:
        fs = FileStore(settings.docs_path)
        loaded = fs.load_docs()
        docs = [Doc(source=str(d.path), content=d.text) for d in loaded]
        _index = FaissIndex(docs, api_key=settings.openai_api_key)
    return _index



def kb_search(query: str, k: int = 3):
    index = _get_index()
    hits = index.search(query, k)

    if not hits:
        return []

    return [
        {
            "title": Path(doc.source).name,
            "snippet": doc.content[:300],
            "score": score,
        }
        for doc, score in hits
    ]
