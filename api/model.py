"""Adaptateur typé entre le modèle (sentiment_app.predict) et le contrat de l'API."""
from __future__ import annotations

from typing import Callable, Literal, TypedDict

from sentiment_app.predict import Prediction, predict
from sentiment_app.predict import load_model as charger_modele

ApiLabel = Literal["POSITIVE", "NEGATIVE", "INDETERMINE"]


class ApiPrediction(TypedDict):
    label: ApiLabel
    score: float


class SentimentClassifier:
    def __init__(
        self,
        predictor: Callable[[str], Prediction] = predict,
        abstention_threshold: float = 0.60,
    ) -> None:
        if not 0.0 <= abstention_threshold <= 1.0:
            raise ValueError("Le seuil d'abstention doit être compris entre 0 et 1.")
        self._predictor = predictor
        self._abstention_threshold = abstention_threshold

    def predict(self, text: str) -> ApiPrediction:
        result = self._predictor(text)
        labels: dict[str, ApiLabel] = {
            "positive": "POSITIVE",
            "negative": "NEGATIVE",
        }
        label = labels.get(result["label"])
        if label is None:
            raise ValueError("Le modèle a renvoyé une étiquette inconnue.")
        score = result["score"]
        if score < self._abstention_threshold:
            label = "INDETERMINE"
        return {"label": label, "score": score}


SEUIL_ABSTENTION = 0.60


def load_classifier() -> SentimentClassifier:
    """Charge le modèle (FileNotFoundError s'il manque) et renvoie le classifieur de l'API."""
    charger_modele()
    return SentimentClassifier(abstention_threshold=SEUIL_ABSTENTION)


# Nom utilisé par la commande « sentiment predict » (sentiment_app/cli.py)
load_model = load_classifier
