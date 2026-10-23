"""Évalue le jeu d'or indépendant du jeu d'entraînement."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
GOLD_PATH = Path(__file__).resolve().parents[1] / "data" / "jeu_or.csv"
REQUIRED_COLUMNS = {"text", "attendu", "difficulte", "erreur_connue"}


def evaluate_gold(frame: pd.DataFrame) -> dict[str, int]:
    from api.model import SentimentClassifier

    missing = REQUIRED_COLUMNS - set(frame.columns)
    if missing:
        raise ValueError(f"Colonnes manquantes dans le jeu d'or : {sorted(missing)}")
    if len(frame) != 20:
        raise ValueError(f"Le jeu d'or doit contenir exactement 20 avis, reçu {len(frame)}.")
    if frame["text"].isna().any() or frame["attendu"].isna().any():
        raise ValueError("Le jeu d'or contient un avis ou une étiquette vide.")

    classifier = SentimentClassifier()
    results = [classifier.predict(str(text)) for text in frame["text"]]
    expected = frame["attendu"].str.upper().tolist()
    known = frame["erreur_connue"].fillna("").astype(str).str.strip().tolist()
    abstentions = sum(
        result["label"] == "INDETERMINE"
        for result in results
    )
    correct = sum(
        result["label"] == truth
        for result, truth in zip(results, expected, strict=True)
    )
    known_errors = sum(
        result["label"] != "INDETERMINE"
        and result["label"] != truth
        and bool(reason)
        for result, truth, reason in zip(results, expected, known, strict=True)
    )
    frank_errors = sum(
        result["label"] != "INDETERMINE"
        and result["label"] != truth
        and not reason
        for result, truth, reason in zip(results, expected, known, strict=True)
    )
    return {
        "total": len(frame),
        "justes": correct,
        "abstentions": abstentions,
        "erreurs_connues": known_errors,
        "erreurs_franches": frank_errors,
    }


def main() -> None:
    if not GOLD_PATH.is_file():
        raise FileNotFoundError(f"Jeu d'or absent : {GOLD_PATH}")
    results = evaluate_gold(pd.read_csv(GOLD_PATH))
    print("Bilan du jeu d'or")
    for key, value in results.items():
        print(f"{key} : {value}")


if __name__ == "__main__":
    main()
