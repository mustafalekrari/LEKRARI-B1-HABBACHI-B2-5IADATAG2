"""Entraînement reproductible du classifieur de sentiment."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
DEMO_DATA = ROOT / "data" / "demo_reviews.csv"
MODEL_PATH = ROOT / "models" / "sentiment.joblib"
METRICS_PATH = ROOT / "models" / "metrics.json"
RANDOM_STATE = 42
ACCEPTANCE_THRESHOLD = 0.85
ALLOCINE_SAMPLE_SIZE = 20_000


def load_allocine() -> pd.DataFrame:
    """Charge un échantillon équilibré de 20 000 avis du corpus Allociné."""
    try:
        from datasets import load_dataset
    except ImportError as error:
        raise RuntimeError(
            "Le paquet 'datasets' est requis pour --allocine. "
            "Installez les dépendances avec : pip install -r requirements.txt"
        ) from error

    dataset = load_dataset("allocine", split="train")
    text_column = (
        "review" if "review" in dataset.column_names
        else "text" if "text" in dataset.column_names
        else None
    )
    if text_column is None:
        raise ValueError(
            "Le corpus Allociné doit contenir une colonne 'review' ou 'text'."
        )
    if len(dataset) < ALLOCINE_SAMPLE_SIZE:
        raise ValueError(
            f"Le corpus Allociné contient moins de {ALLOCINE_SAMPLE_SIZE} avis."
        )
    examples = dataset.shuffle(seed=RANDOM_STATE).select(range(ALLOCINE_SAMPLE_SIZE))
    if not set(examples["label"]).issubset({0, 1}):
        raise ValueError("Le corpus Allociné contient des étiquettes autres que 0 et 1.")
    selected = [
        {
            "review": item[text_column],
            "label": "positive" if item["label"] == 1 else "negative",
        }
        for item in examples
    ]
    return pd.DataFrame(selected, columns=["review", "label"])


def load_demo() -> pd.DataFrame:
    if not DEMO_DATA.exists():
        from src.make_demo import make_reviews

        DEMO_DATA.parent.mkdir(parents=True, exist_ok=True)
        make_reviews().to_csv(DEMO_DATA, index=False, encoding="utf-8")
    frame = pd.read_csv(DEMO_DATA)
    validate_dataset(frame)
    return frame


def validate_dataset(frame: pd.DataFrame) -> None:
    required = {"review", "label"}
    if not required.issubset(frame.columns):
        raise ValueError("Le jeu de données doit contenir les colonnes 'review' et 'label'.")
    frame.dropna(subset=["review", "label"], inplace=True)
    frame["review"] = frame["review"].astype(str).str.strip()
    frame["label"] = frame["label"].astype(str).str.strip().str.lower()
    frame.drop(frame[frame["review"] == ""].index, inplace=True)
    if frame.empty or set(frame["label"].unique()) != {"negative", "positive"}:
        raise ValueError("Les deux classes attendues sont 'negative' et 'positive'.")


def train(frame: pd.DataFrame, source: str) -> dict[str, object]:
    validate_dataset(frame)
    train_texts, test_texts, train_labels, test_labels = train_test_split(
        frame["review"],
        frame["label"],
        test_size=0.2,
        random_state=RANDOM_STATE,
        stratify=frame["label"],
    )
    model = Pipeline(
        [
            ("vectorizer", TfidfVectorizer(ngram_range=(1, 2), min_df=2)),
            (
                "classifier",
                LogisticRegression(max_iter=1000, random_state=RANDOM_STATE, C=0.5),
            ),
        ]
    )
    model.fit(train_texts, train_labels)
    predictions = model.predict(test_texts)
    score = float(f1_score(test_labels, predictions, average="macro"))
    vectorizer = model.named_steps["vectorizer"]
    metrics: dict[str, object] = {
        "source": source,
        "dataset_size": int(len(frame)),
        "train_size": int(len(train_texts)),
        "test_size": int(len(test_texts)),
        "class_counts": {
            str(label): int(count)
            for label, count in frame["label"].value_counts().sort_index().items()
        },
        "random_state": RANDOM_STATE,
        "model": (
            "TfidfVectorizer(ngram_range=(1, 2), min_df=2) + "
            "LogisticRegression(C=0.5)"
        ),
        "vocabulary_size": len(vectorizer.vocabulary_),
        "f1_macro": round(score, 3),
        "acceptance_threshold": ACCEPTANCE_THRESHOLD,
        "accepted": score >= ACCEPTANCE_THRESHOLD,
    }

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    METRICS_PATH.write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Source : {source}, {len(frame)} avis")
    print(f"{len(train_texts)} avis d'entraînement, {len(test_texts)} de test")
    print(f"Vocabulaire : {metrics['vocabulary_size']} termes")
    print(f"F1 macro sur le jeu de test : {score:.3f} (seuil {ACCEPTANCE_THRESHOLD:.2f})")
    if not metrics["accepted"]:
        raise RuntimeError(
            f"F1 macro {score:.3f} inférieur au seuil d'acceptation "
            f"{ACCEPTANCE_THRESHOLD:.2f}; métriques sauvegardées pour analyse."
        )
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--allocine",
        action="store_true",
        help="entraîner sur 20 000 avis du corpus Allociné",
    )
    args = parser.parse_args()

    if args.allocine:
        frame = load_allocine()
        source = "allocine"
    else:
        frame = load_demo()
        source = "demo"
    train(frame, source)


if __name__ == "__main__":
    main()
