"""Recherche des passages les plus proches d'une question."""
from __future__ import annotations

from dataclasses import dataclass

import chromadb
from chromadb.api.types import Where

from rag.index import Embedder, get_collection


@dataclass
class Hit:
    texte: str
    source: str
    section: str
    tp: str
    score: float          # similarité cosinus, 1 = identique


class Retriever:
    def __init__(
        self,
        emb: Embedder | None = None,
        col: chromadb.Collection | None = None,
    ) -> None:
        self.emb = emb or Embedder()
        self.col = col if col is not None else get_collection()

    def search(self, question: str, k: int = 4, tp: str | None = None) -> list[Hit]:
        where: Where | None = {"tp": tp} if tp else None
        res = self.col.query(
            query_embeddings=self.emb.encode([question]),
            n_results=k,
            where=where,
        )
        documents = res["documents"]
        metadatas = res["metadatas"]
        distances = res["distances"]
        if documents is None or metadatas is None or distances is None:
            return []
        hits = []
        for doc, meta, dist in zip(
            documents[0],
            metadatas[0],
            distances[0],
            strict=True,
        ):
            if doc is not None and dist is not None:
                hits.append(
                    Hit(
                        doc,
                        str(meta["source"]),
                        str(meta["section"]),
                        str(meta["tp"]),
                        score=1.0 - dist,
                    )
                )
        return hits
