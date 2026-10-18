from app.services.knowledge import build_index

kb = build_index()
print(f"Indexed {len(kb.chunks)} chunks, vectors shape {kb.vectors.shape}")