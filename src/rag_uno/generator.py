"""Geração da resposta com base nos trechos recuperados."""
from __future__ import annotations

import os

from .loader import Chunk

SYSTEM = (
    "Você é um árbitro de Uno. Responda em português usando SOMENTE os trechos "
    "de regras fornecidos. Cite a seção entre colchetes, ex.: [Cartas de Ação]. "
    "Se os trechos não responderem, diga que não encontrou nas regras fornecidas."
)


def build_context(hits: list[tuple[Chunk, float]]) -> str:
    return "\n\n".join(f"[{c.section}] ({c.source})\n{c.text}" for c, _ in hits)


def answer(question: str, hits: list[tuple[Chunk, float]]) -> str:
    if not hits:
        return "Não encontrei nada nas regras fornecidas sobre isso."
    context = build_context(hits)
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return f"(modo sem LLM — trechos mais relevantes)\n\n{context}"
    import anthropic

    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=os.environ.get("RAG_UNO_MODEL", "claude-sonnet-5-5"),
        max_tokens=800,
        system=SYSTEM,
        messages=[{
            "role": "user",
            "content": f"<regras>\n{context}\n</regras>\n\nPergunta: {question}",
        }],
    )
    return "".join(b.text for b in msg.content if b.type == "text")
