"""Chargement et prédiction avec le modèle entraîné."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal, TypedDict

import joblib
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "sentiment.joblib"
SentimentLabel = Literal["negative", "positive"]


class Prediction(TypedDict):
    label: SentimentLabel
    score: float


@lru_cache(maxsize=1)
def load_model() -> Pipeline:
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Modèle absent ({MODEL_PATH.relative_to(ROOT)}). "
            "Lancez d'abord python src/train.py."
        )
    model = joblib.load(MODEL_PATH)
    if not isinstance(model, Pipeline):
        raise TypeError("Le fichier du modèle ne contient pas un pipeline valide.")
    return model


def predict(text: str) -> Prediction:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Le texte à classer ne peut pas être vide.")
    model = load_model()
    probabilities = model.predict_proba([text])[0]
    classes = model.classes_
    best_index = int(probabilities.argmax())
    labels: dict[str, SentimentLabel] = {
        "negative": "negative",
        "positive": "positive",
    }
    label = labels.get(str(classes[best_index]))
    if label is None:
        raise ValueError("Le modèle contient une étiquette inconnue.")
    return {
        "label": label,
        "score": float(probabilities[best_index]),
    }


if __name__ == "__main__":
    import argparse

    cli = argparse.ArgumentParser(description="Classer un avis avec le modèle entraîné.")
    cli.add_argument("text", help="avis à classer")
    args = cli.parse_args()
    print(predict(args.text))
