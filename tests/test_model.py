"""Contrôles du modèle et des métriques versionnées."""
import json
from pathlib import Path

import pytest

METRICS_PATH = Path(__file__).resolve().parents[1] / "models" / "metrics.json"
MODEL_PATH = METRICS_PATH.with_name("sentiment.joblib")


def test_metrics_file_exists():
    assert METRICS_PATH.is_file(), "Lancez python src/train.py pour créer models/metrics.json"


def test_metrics_meet_acceptance_threshold():
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    assert metrics["f1_macro"] >= metrics["acceptance_threshold"]
    assert metrics["accepted"] is True


@pytest.mark.skipif(not MODEL_PATH.is_file(), reason="modèle régénérable absent en CI")
def test_predict_returns_label_and_confidence():
    from src.predict import predict

    result = predict("Livraison rapide, produit conforme, je recommande.")
    assert result["label"] in {"negative", "positive"}
    assert 0.0 <= result["score"] <= 1.0


@pytest.mark.skipif(not MODEL_PATH.is_file(), reason="modèle régénérable absent en CI")
def test_predict_rejects_blank_text():
    from src.predict import predict

    with pytest.raises(ValueError, match="vide"):
        predict("  ")
