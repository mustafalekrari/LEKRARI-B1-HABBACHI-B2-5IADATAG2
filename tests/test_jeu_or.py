"""Contrôles du jeu d'or indépendant des données d'entraînement."""
from pathlib import Path

import pandas as pd
import pytest

from api.model import SentimentClassifier
from src.bilan_jeu_or import evaluate_gold

ROOT = Path(__file__).resolve().parents[1]
GOLD_PATH = ROOT / "data" / "jeu_or.csv"
MODEL_PATH = ROOT / "models" / "sentiment.joblib"


@pytest.mark.skipif(not MODEL_PATH.is_file(), reason="modèle régénérable absent en CI")
def test_gold_set_has_twenty_authored_examples_and_hard_cases():
    frame = pd.read_csv(GOLD_PATH)
    assert len(frame) == 20
    assert {"text", "attendu", "difficulte", "erreur_connue"} <= set(frame.columns)
    assert frame["text"].str.strip().ne("").all()
    assert frame["difficulte"].fillna("").str.strip().ne("").sum() >= 5


@pytest.mark.skipif(not MODEL_PATH.is_file(), reason="modèle régénérable absent en CI")
def test_gold_summary_counts_predictions():
    summary = evaluate_gold(pd.read_csv(GOLD_PATH))
    assert summary["total"] == 20
    assert (
        summary["justes"]
        + summary["abstentions"]
        + summary["erreurs_connues"]
        + summary["erreurs_franches"]
        == 20
    )
    assert 0 <= summary["abstentions"] <= 20


@pytest.mark.skipif(not MODEL_PATH.is_file(), reason="modèle régénérable absent en CI")
@pytest.mark.parametrize(
    ("text", "expected", "known_error"),
    pd.read_csv(GOLD_PATH).fillna("").loc[
        :, ["text", "attendu", "erreur_connue"]
    ].itertuples(index=False, name=None),
)
def test_gold_labels_or_documented_known_errors(
    text: str,
    expected: str,
    known_error: str,
):
    actual = SentimentClassifier().predict(text)["label"]
    if actual == "INDETERMINE":
        return
    if actual != expected and known_error:
        pytest.xfail(f"erreur connue ({known_error}) : {actual} au lieu de {expected}")
    assert actual == expected


def test_gold_evaluator_requires_twenty_rows():
    frame = pd.read_csv(GOLD_PATH).iloc[:19]
    with pytest.raises(ValueError, match="exactement 20"):
        evaluate_gold(frame)
