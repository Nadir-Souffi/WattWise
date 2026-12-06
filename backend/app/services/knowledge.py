import json
import re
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


HEADING = re.compile(r"^(#{1,6})\s+(.*)")
BULLET = re.compile(r"^[-*]\s+")


def markdown_chunks(text: str) -> list[str]:
    """Split a Markdown document into self-contained chunks.

    A chunk is one paragraph or one top-level bullet (with its nested lines),
    prefixed with the headings above it so it still makes sense on its own.
    """
    chunks: list[str] = []
    headings: dict[int, str] = {}   # heading level -> heading text
    block: list[str] = []           # lines of the chunk being built

    def flush():
        lines = [re.sub(r"^[-*]\s+", "", line.strip()) for line in block if line.strip()]
        block.clear()
        body = " ".join(lines).replace("**", "")
        if len(body) > 40:
            context = " / ".join(headings[level] for level in sorted(headings))
            chunks.append(f"{context}: {body}" if context else body)

    for line in text.splitlines():
        match = HEADING.match(line)
        if match:
            flush()
            level = len(match.group(1))
            headings[level] = match.group(2).strip()
            for deeper in [lv for lv in headings if lv > level]:
                del headings[deeper]
        elif not line.strip():
            flush()                  # a blank line ends the current chunk
        elif BULLET.match(line):
            flush()                  # a new top-level bullet starts a new chunk
            block.append(line)
        else:
            block.append(line)       # paragraph text, or an indented nested line
    flush()
    return chunks


def load_chunks(kb_dir: Path = KB_DIR) -> list[Chunk]:
    chunks = []
    for path in sorted(kb_dir.glob("*.md")):
        for text in markdown_chunks(path.read_text(encoding="utf-8")):
            chunks.append(Chunk(source=path.name, text=text))
    return chunks


class KnowledgeBase:
    def __init__(self, chunks: list[Chunk], vectors: np.ndarray, embed=embed_texts):
        self.chunks = chunks
        self.vectors = vectors
        self._embed = embed

    def search(
        self,
        question: str,
        top_k: int = RAG_TOP_K,
        min_score: float = RAG_MIN_SCORE,
        max_per_source: int = 2,
    ) -> list[SearchHit]:
        q_vector = self._embed([question])[0]
        scores = self.vectors @ q_vector

        hits: list[SearchHit] = []
        per_source: dict[str, int] = {}
        for i in np.argsort(scores)[::-1]:          # best score first
            if scores[i] < min_score or len(hits) >= top_k:
                break
            source = self.chunks[i].source
            if per_source.get(source, 0) >= max_per_source:
                continue                            # that file already filled its quota
            per_source[source] = per_source.get(source, 0) + 1
            hits.append(SearchHit(self.chunks[i], float(scores[i])))
        return hits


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