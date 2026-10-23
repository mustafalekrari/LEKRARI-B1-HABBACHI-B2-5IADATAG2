"""Client HTTP et traduction du contrat API pour l'interface."""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal

import httpx

ApiLabel = Literal["POSITIVE", "NEGATIVE", "INDETERMINE"]
API_URL = os.environ.get("SENTIMENT_API_URL", "http://127.0.0.1:8000")
REFUS = "Texte refusé : vide, fait d'espaces, ou de plus de 2000 caractères."
SANS_MODELE = "Modèle non chargé : lancez python src/train.py."
INJOIGNABLE = "API injoignable : lancez d'abord uvicorn api.main:app."
REPONSE_INVALIDE = "Réponse invalide de l'API."
VERDICTS: dict[ApiLabel, str] = {
    "POSITIVE": "Avis positif",
    "NEGATIVE": "Avis négatif",
    "INDETERMINE": "Je ne sais pas : à faire vérifier par un humain",
}


@dataclass(frozen=True)
class Reponse:
    ok: bool
    label: ApiLabel | None = None
    score: float | None = None
    message: str = ""


def creer_session() -> httpx.Client:
    return httpx.Client(base_url=API_URL, timeout=10.0)


def _erreur_http(status_code: int) -> Reponse:
    if status_code == 422:
        return Reponse(ok=False, message=REFUS)
    if status_code == 503:
        return Reponse(ok=False, message=SANS_MODELE)
    return Reponse(
        ok=False,
        message=f"Erreur interne de l'API (HTTP {status_code}).",
    )


def _predire(session: httpx.Client, text: str) -> Reponse:
    try:
        response = session.post("/predict", json={"text": text})
    except httpx.RequestError:
        return Reponse(ok=False, message=INJOIGNABLE)
    if response.status_code != 200:
        return _erreur_http(response.status_code)
    try:
        data = response.json()
        label = data["label"]
        score = float(data["score"])
        if label == "POSITIVE":
            api_label: ApiLabel = "POSITIVE"
        elif label == "NEGATIVE":
            api_label = "NEGATIVE"
        elif label == "INDETERMINE":
            api_label = "INDETERMINE"
        else:
            raise ValueError("étiquette hors contrat")
        if not 0.0 <= score <= 1.0:
            raise ValueError("réponse hors contrat")
    except (KeyError, TypeError, ValueError):
        return Reponse(ok=False, message=REPONSE_INVALIDE)
    return Reponse(ok=True, label=api_label, score=score)


def sante(session: httpx.Client) -> Reponse:
    try:
        response = session.get("/health")
    except httpx.RequestError:
        return Reponse(ok=False, message=INJOIGNABLE)
    if response.status_code != 200:
        return _erreur_http(response.status_code)
    try:
        data = response.json()
        if data["status"] != "ok":
            raise ValueError("statut hors contrat")
        message = f"{data['model']} ({data['artifact']})"
    except (KeyError, TypeError, ValueError):
        return Reponse(ok=False, message=REPONSE_INVALIDE)
    return Reponse(ok=True, message=message)


def predire(session: httpx.Client, text: str) -> Reponse:
    return _predire(session, text)


def predire_lot(session: httpx.Client, texts: list[str]) -> list[Reponse]:
    return [_predire(session, text) for text in texts]


def resumer(responses: list[Reponse]) -> dict[str, int]:
    return {
        label: sum(response.label == label for response in responses)
        for label in ("INDETERMINE", "NEGATIVE", "POSITIVE")
    }
