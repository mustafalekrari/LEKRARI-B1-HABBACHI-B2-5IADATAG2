"""Tests unitaires de la logique de l'interface."""
import pandas as pd
import pytest

from ui.helpers import classer, predire_lot, resumer


def predict(text: str) -> dict[str, str | float]:
    if "incertain" in text:
        return {"label": "negative", "score": 0.55}
    label = "negative" if "cassé" in text else "positive"
    return {"label": label, "score": 0.93}


def test_classer_marks_low_confidence_for_human_review():
    result = classer("avis incertain", predict)
    assert result["verdict"] == "à vérifier"
    assert result["incertain"] is True


def test_predire_lot_filters_blank_rows_and_resumes():
    frame = pd.DataFrame({"review": ["Produit cassé", "Très bon produit", "  ", None]})
    predictions = predire_lot(frame, predict)
    summary = resumer(predictions)
    assert len(predictions) == 2
    assert summary["total"] == 2
    assert summary["negatifs"] == 1
    assert summary["part_negatifs"] == 50.0
    assert summary["a_verifier"] == 0


def test_predire_lot_rejects_missing_or_empty_reviews():
    with pytest.raises(KeyError, match="review"):
        predire_lot(pd.DataFrame({"text": ["avis"]}), predict)
    with pytest.raises(ValueError, match="aucun avis"):
        predire_lot(pd.DataFrame({"review": ["", None]}), predict)
