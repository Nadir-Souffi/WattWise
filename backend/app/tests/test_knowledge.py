import numpy as np

from app.services.knowledge import build_index, load_chunks, load_index
from app.services.knowledge import build_index, load_chunks, load_index, markdown_chunks

VOCAB = ["summer", "tranche", "stamp"]


def fake_embed(texts):
    """A tiny stand-in for the real model: one dimension per keyword."""
    vectors = []
    for text in texts:
        v = np.array([1.0 if word in text.lower() else 0.0 for word in VOCAB])
        norm = np.linalg.norm(v)
        vectors.append(v / norm if norm else v)
    return np.array(vectors)


def write_kb(folder):
    (folder / "a.md").write_text(
        "# Title\n\n"
        "Air conditioning uses a lot of power in summer.\n\n"
        "Short.\n\n"
        "The third tranche is the most expensive tranche on the bill.",
        encoding="utf-8",
    )
    (folder / "b.md").write_text(
        "The stamp duty is added when you pay in cash at the counter.",
        encoding="utf-8",
    )


def make_kb(tmp_path):
    kb_dir = tmp_path / "kb"
    kb_dir.mkdir()
    write_kb(kb_dir)
    return build_index(kb_dir, tmp_path / "index", embed=fake_embed)


def test_load_chunks_splits_paragraphs_and_skips_noise(tmp_path):
    write_kb(tmp_path)
    chunks = load_chunks(tmp_path)
    assert len(chunks) == 3
    assert {c.source for c in chunks} == {"a.md", "b.md"}
    assert all(len(c.text) > 40 for c in chunks)


def test_search_finds_best_chunk(tmp_path):
    kb = make_kb(tmp_path)
    hits = kb.search("How do I cut my summer bill?", min_score=0.3)
    assert len(hits) == 1
    assert hits[0].chunk.source == "a.md"
    assert "summer" in hits[0].chunk.text


def test_search_returns_nothing_when_irrelevant(tmp_path):
    kb = make_kb(tmp_path)
    assert kb.search("Who won the football match?", min_score=0.3) == []


def test_search_respects_top_k(tmp_path):
    kb = make_kb(tmp_path)
    hits = kb.search("summer tranche stamp", top_k=2, min_score=0.3)
    assert len(hits) == 2


def test_markdown_chunks_keep_headings_and_nested_bullets():
    text = (
        "# Guide\n\n"
        "## Tranches\n"
        "- **Tranche 1:**\n"
        "  - Limit: 0 to 125 kWh per quarter.\n"
        "  - Price: 1.78 DA per kWh.\n"
        "- **Tranche 2:**\n"
        "  - Limit: 125 to 250 kWh per quarter.\n"
        "  - Price: 4.18 DA per kWh.\n"
    )
    chunks = markdown_chunks(text)
    assert len(chunks) == 2
    assert chunks[0] == "Guide / Tranches: Tranche 1: Limit: 0 to 125 kWh per quarter. Price: 1.78 DA per kWh."


def test_heading_directly_followed_by_bullets_is_not_lost():
    chunks = markdown_chunks("## Taxes\n- **TVA:** applied to energy consumed, 9 percent or 19 percent.\n")
    assert len(chunks) == 1
    assert chunks[0].startswith("Taxes: TVA:")

def test_index_can_be_saved_and_loaded(tmp_path):
    built = make_kb(tmp_path)
    loaded = load_index(tmp_path / "index", embed=fake_embed)
    assert loaded.chunks == built.chunks
    assert np.allclose(loaded.vectors, built.vectors)