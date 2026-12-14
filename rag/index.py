"""Index vectoriel persistant (ChromaDB) et modèle d'embedding partagé."""
from __future__ import annotations

import os
from typing import cast

import chromadb
import numpy as np
from chromadb.api.types import Embeddings
from chromadb.config import Settings
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

from rag.chunking import Chunk

load_dotenv()

EMB_MODEL = os.getenv("EMB_MODEL", "ibm-granite/granite-embedding-107m-multilingual")
CHROMA_DIR = os.getenv("CHROMA_DIR", "data/chroma")
COLLECTION = "cours"


class Embedder:
    """Un seul modèle chargé pour toute l'application (chargement mesuré : 2 à 4 s)."""

    def __init__(self, name: str = EMB_MODEL) -> None:
        # .float() : le modèle est publié en bfloat16, très lent sur beaucoup de processeurs
        self.model = SentenceTransformer(name).float()

    def encode(self, textes: list[str]) -> Embeddings:
        vectors = self.model.encode(
            textes, normalize_embeddings=True, batch_size=32
        ).astype(np.float32, copy=False)
        return cast(Embeddings, [vector for vector in vectors])

    def trop_longs(self, textes: list[str]) -> int:
        """Nombre de textes qui dépassent la longueur maximale du modèle (donc tronqués)."""
        tok, limite = self.model.tokenizer, self.model.max_seq_length
        return sum(len(tok(t)["input_ids"]) > limite for t in textes)


def get_collection(path: str = CHROMA_DIR, name: str = COLLECTION) -> chromadb.Collection:
    client = chromadb.PersistentClient(
        path=path,
        settings=Settings(anonymized_telemetry=False),   # rien ne sort (section 5.5)
    )
    # Espace cosinus : avec des vecteurs normalisés, distance = 1 - cos
    return client.get_or_create_collection(name, metadata={"hnsw:space": "cosine"})


def ajouter(
    col: chromadb.Collection, emb: Embedder, chunks: list[Chunk]
) -> int:
    """Insère ou remplace (upsert) les chunks ; renvoie le nombre insérés."""
    if not chunks:
        return 0
    col.upsert(
        ids=[str(c.metadata["chunk_id"]) for c in chunks],
        embeddings=emb.encode([c.texte for c in chunks]),
        documents=[c.texte for c in chunks],
        metadatas=[c.metadata for c in chunks],
    )
    return len(chunks)
