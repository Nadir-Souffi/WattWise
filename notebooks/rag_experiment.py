from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

KB_DIR = Path("data/knowledge_base")


def load_chunks():
    chunks = []
    for path in sorted(KB_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for part in text.split("\n\n"):          # one chunk per paragraph
            part = part.strip()
            if len(part) > 40 and not part.startswith("#"):
                chunks.append({"source": path.name, "text": part})
    return chunks


chunks = load_chunks()
print(f"{len(chunks)} chunks loaded")

model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
vectors = model.encode([c["text"] for c in chunks], normalize_embeddings=True)
print("Vector shape:", vectors.shape)

while True:
    question = input("\nQuestion (empty to quit): ").strip()
    if not question:
        break
    q_vector = model.encode([question], normalize_embeddings=True)[0]
    scores = vectors @ q_vector                  # cosine similarity with every chunk
    for i in np.argsort(scores)[::-1][:3]:       # the 3 best matches
        print(f"{scores[i]:.2f}  [{chunks[i]['source']}]  {chunks[i]['text'][:110]}...")