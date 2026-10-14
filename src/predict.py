"""Chargement et prédiction avec le modèle entraîné."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import joblib

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "sentiment.joblib"


@lru_cache(maxsize=1)
def load_model():
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Modèle absent ({MODEL_PATH.relative_to(ROOT)}). "
            "Lancez d'abord python src/train.py."
        )
    return joblib.load(MODEL_PATH)


def predict(text: str) -> dict[str, str | float]:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Le texte à classer ne peut pas être vide.")
    model = load_model()
    probabilities = model.predict_proba([text])[0]
    classes = model.classes_
    best_index = int(probabilities.argmax())
    return {
        "label": str(classes[best_index]),
        "score": float(probabilities[best_index]),
    }


if __name__ == "__main__":
    import argparse

    cli = argparse.ArgumentParser(description="Classer un avis avec le modèle entraîné.")
    cli.add_argument("text", help="avis à classer")
    args = cli.parse_args()
    print(predict(args.text))
