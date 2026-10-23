"""Évaluation reproductible et affichage des erreurs du modèle."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

MODEL_PATH = ROOT / "models" / "sentiment.joblib"


def evaluate(frame: pd.DataFrame, source: str) -> None:
    import joblib

    from src.train import validate_dataset

    validate_dataset(frame)
    if not MODEL_PATH.is_file():
        command = "python src/train.py --allocine" if source == "allocine" else "python src/train.py"
        raise FileNotFoundError(f"Modèle absent : lancez d'abord {command}")
    _, test_texts, _, test_labels = train_test_split(
        frame["review"],
        frame["label"],
        test_size=0.2,
        random_state=42,
        stratify=frame["label"],
    )
    model = joblib.load(MODEL_PATH)
    predictions = model.predict(test_texts)
    labels = ["negative", "positive"]
    print(f"Source : {source}, {len(frame)} avis")
    print("Matrice de confusion (lignes = vrai, colonnes = prédit)")
    print(
        pd.DataFrame(
            confusion_matrix(test_labels, predictions, labels=labels),
            index=labels,
            columns=labels,
        ).to_string()
    )
    print(classification_report(test_labels, predictions, labels=labels, zero_division=0))

    errors = pd.DataFrame(
        {"review": test_texts, "true": test_labels, "predicted": predictions}
    )
    errors = errors[errors["true"] != errors["predicted"]]
    print(f"Erreurs : {len(errors)} sur {len(test_texts)}")
    for _, row in errors.head(10).iterrows():
        print(f"- attendu={row['true']}, prédit={row['predicted']} : {row['review']}")


def main() -> None:
    import argparse

    from src.train import load_allocine, load_demo

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allocine", action="store_true")
    args = parser.parse_args()
    frame = load_allocine() if args.allocine else load_demo()
    evaluate(frame, "allocine" if args.allocine else "demo")


if __name__ == "__main__":
    main()
