"""Carrega documentos de regras (.md, .txt, .pdf) e os divide em trechos."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Chunk:
    source: str
    section: str
    text: str


def read_file(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as e:  # pragma: no cover
            raise RuntimeError("Instale o extra pdf: pip install -e '.[pdf]'") from e
        return "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)
    return path.read_text(encoding="utf-8")


def chunk_text(text: str, source: str, max_chars: int = 800) -> list[Chunk]:
    """Divide por títulos markdown; seções longas são quebradas por parágrafo."""
    chunks: list[Chunk] = []
    section = "Introdução"
    buf: list[str] = []

    def flush() -> None:
        body = "\n".join(buf).strip()
        buf.clear()
        if not body:
            return
        piece = ""
        for para in re.split(r"\n\s*\n", body):
            if piece and len(piece) + len(para) > max_chars:
                chunks.append(Chunk(source, section, piece.strip()))
                piece = ""
            piece += para + "\n\n"
        if piece.strip():
            chunks.append(Chunk(source, section, piece.strip()))

    for line in text.splitlines():
        m = re.match(r"^#{1,6}\s+(.*)", line)
        if m:
            flush()
            section = m.group(1).strip()
        else:
            buf.append(line)
    flush()
    return chunks


def load_corpus(*dirs: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for d in dirs:
        if not d.exists():
            continue
        for p in sorted(d.rglob("*")):
            if p.suffix.lower() in {".md", ".txt", ".pdf"}:
                chunks.extend(chunk_text(read_file(p), p.name))
    return chunks
