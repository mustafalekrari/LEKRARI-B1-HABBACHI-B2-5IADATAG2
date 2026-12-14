"""Rechercher les passages du cours les plus proches d'une question."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rag.retrieve import Retriever  # noqa: E402


def main() -> int:
    if len(sys.argv) < 2:
        print('Usage : python scripts/t5_recherche.py "question" [TP7]')
        return 2
    retriever = Retriever()
    question = sys.argv[1]
    tp = sys.argv[2] if len(sys.argv) > 2 else None
    for hit in retriever.search(question, k=4, tp=tp):
        print(f"{hit.score:.2f}  {hit.tp:6s} {hit.source} § {hit.section}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
