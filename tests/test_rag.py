from rag_uno.loader import chunk_text
from rag_uno.retriever import BM25Retriever

TEXT = """# Pontuação
Coringa vale 50 pontos.

# Dizer UNO
Quem esquecer de gritar UNO compra 2 cartas.
"""


def test_chunks_by_heading():
    chunks = chunk_text(TEXT, "t.md")
    assert [c.section for c in chunks] == ["Pontuação", "Dizer UNO"]


def test_retrieval_picks_right_section():
    r = BM25Retriever(chunk_text(TEXT, "t.md"))
    assert r.search("quanto vale o coringa?", 1)[0][0].section == "Pontuação"
    assert r.search("esqueci de falar UNO", 1)[0][0].section == "Dizer UNO"


def test_empty_query_no_hits():
    assert BM25Retriever(chunk_text(TEXT, "t.md")).search("zzz") == []
