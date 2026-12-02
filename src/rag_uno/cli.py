from __future__ import annotations

import argparse
from pathlib import Path

from .generator import answer
from .loader import load_corpus
from .retriever import BM25Retriever

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    ap = argparse.ArgumentParser(prog="rag-uno", description="Pergunte sobre as regras do Uno")
    ap.add_argument("question", nargs="?", help="pergunta (omita para modo interativo)")
    ap.add_argument("-k", type=int, default=4, help="trechos recuperados")
    ap.add_argument("--data", type=Path, nargs="*",
                    default=[ROOT / "data", ROOT / "data" / "raw"])
    args = ap.parse_args()

    retriever = BM25Retriever(load_corpus(*args.data))

    def ask(q: str) -> None:
        print(answer(q, retriever.search(q, args.k)))

    if args.question:
        ask(args.question)
        return
    while (q := input("Pergunta (vazio p/ sair): ").strip()):
        ask(q)
        print()


if __name__ == "__main__":
    main()
