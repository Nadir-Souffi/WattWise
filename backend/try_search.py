import sys

from app.services.knowledge import load_index

question = " ".join(sys.argv[1:])
hits = load_index().search(question)

if not hits:
    print("No relevant passage found")
for hit in hits:
    print(f"{hit.score:.2f} [{hit.chunk.source}] {hit.chunk.text[:100]}...")