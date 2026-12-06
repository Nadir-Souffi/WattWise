import sys

import numpy as np

from app.services.knowledge import load_index

kb = load_index()
question = " ".join(sys.argv[1:])
scores = kb.vectors @ kb._embed([question])[0]

for rank, i in enumerate(np.argsort(scores)[::-1][:8], start=1):
    chunk = kb.chunks[i]
    print(f"{rank}. {scores[i]:.2f}  [{chunk.source}]  {chunk.text[:110]}...")