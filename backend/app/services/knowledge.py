import json
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

from app.core.config import EMBEDDING_MODEL, INDEX_DIR, KB_DIR, RAG_MIN_SCORE, RAG_TOP_K


@dataclass
class Chunk:
    source: str     # file name, used later for citations
    text: str


@dataclass
class SearchHit:
    chunk: Chunk
    score: float


@lru_cache(maxsize=1)
def _get_model():
    # Imported here so that starting the app and running the tests stays fast
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(EMBEDDING_MODEL)


def embed_texts(texts: list[str]) -> np.ndarray:
    return _get_model().encode(texts, normalize_embeddings=True)


def load_chunks(kb_dir: Path = KB_DIR) -> list[Chunk]:
    chunks = []
    for path in sorted(kb_dir.glob("*.md")):
        for part in path.read_text(encoding="utf-8").split("\n\n"):
            part = part.strip()
            if len(part) > 40 and not part.startswith("#"):
                chunks.append(Chunk(source=path.name, text=part))
    return chunks


class KnowledgeBase:
    def __init__(self, chunks: list[Chunk], vectors: np.ndarray, embed=embed_texts):
        self.chunks = chunks
        self.vectors = vectors
        self._embed = embed

    def search(self, question: str, top_k: int = RAG_TOP_K, min_score: float = RAG_MIN_SCORE) -> list[SearchHit]:
        q_vector = self._embed([question])[0]
        scores = self.vectors @ q_vector
        best = np.argsort(scores)[::-1][:top_k]
        return [SearchHit(self.chunks[i], float(scores[i])) for i in best if scores[i] >= min_score]


def build_index(kb_dir: Path = KB_DIR, index_dir: Path = INDEX_DIR, embed=embed_texts) -> KnowledgeBase:
    chunks = load_chunks(kb_dir)
    if not chunks:
        raise ValueError(f"No documents found in {kb_dir}")
    vectors = embed([c.text for c in chunks])

    index_dir.mkdir(parents=True, exist_ok=True)
    np.save(index_dir / "vectors.npy", vectors)
    (index_dir / "chunks.json").write_text(
        json.dumps([asdict(c) for c in chunks], ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return KnowledgeBase(chunks, vectors, embed)


def load_index(index_dir: Path = INDEX_DIR, embed=embed_texts) -> KnowledgeBase:
    vectors = np.load(index_dir / "vectors.npy")
    raw = json.loads((index_dir / "chunks.json").read_text(encoding="utf-8"))
    return KnowledgeBase([Chunk(**c) for c in raw], vectors, embed)