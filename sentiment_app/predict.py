"""Chargement et prédiction avec le modèle entraîné."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Literal, TypedDict

import joblib
from sklearn.pipeline import Pipeline

RACINE = Path(__file__).resolve().parents[1]


def chemin_modele() -> Path:
    """Emplacement du modèle : la variable SENTIMENT_MODELE, sinon models/ à la racine."""
    return Path(
        os.environ.get("SENTIMENT_MODELE") or RACINE / "models" / "sentiment.joblib"
    )


MODELE = chemin_modele()
SentimentLabel = Literal["negative", "positive"]


class Prediction(TypedDict):
    label: SentimentLabel
    score: float


@lru_cache(maxsize=1)
def load_model() -> Pipeline:
    chemin = chemin_modele()
    if not chemin.is_file():
        raise FileNotFoundError(
            f"modèle introuvable : {chemin}. Lancez python src/train.py, "
            "ou indiquez son chemin dans la variable SENTIMENT_MODELE"
        )
    model = joblib.load(chemin)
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


def main(argv: list[str] | None = None) -> int:
    """« python src/predict.py "texte" » : la commande du TP2, toujours valable."""
    import argparse

    cli = argparse.ArgumentParser(description="Classer un avis avec le modèle entraîné.")
    cli.add_argument("text", help="avis à classer")
    args = cli.parse_args(argv)
    resultat = predict(args.text)
    print(f"{resultat['label']} (confiance {resultat['score']:.0%})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
