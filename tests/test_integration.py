"""Tests d'intégration du cycle de vie et des erreurs du service."""
import pytest
from fastapi.testclient import TestClient

import api.main
from api.main import app
from api.model import SentimentClassifier


def test_application_starts_and_serves_real_prediction():
    with TestClient(app) as client:
        health = client.get("/health")
        prediction = client.post(
            "/predict",
            json={"text": "Livraison rapide, produit conforme, je recommande."},
        )
    assert health.status_code == 200
    assert prediction.status_code == 200
    assert prediction.json()["label"] in {"POSITIVE", "NEGATIVE", "INDETERMINE"}


def test_missing_model_returns_503(monkeypatch: pytest.MonkeyPatch):
    def missing_classifier() -> SentimentClassifier:
        raise FileNotFoundError("artifact path must not be exposed")

    monkeypatch.setattr(api.main, "load_classifier", missing_classifier)
    with TestClient(app) as client:
        health = client.get("/health")
        prediction = client.post("/predict", json={"text": "avis"})
    assert health.status_code == 503
    assert prediction.status_code == 503
    assert "artifact path" not in prediction.text


def test_classifier_removed_from_application_returns_503():
    with TestClient(app) as client:
        client.app.state.classifier = None
        response = client.post("/predict", json={"text": "avis"})
    assert response.status_code == 503


@pytest.mark.parametrize("error", [RuntimeError("private"), ValueError("private")])
def test_model_failure_returns_generic_500(
    monkeypatch: pytest.MonkeyPatch,
    error: Exception,
):
    def fail(_: str) -> None:
        raise error

    monkeypatch.setattr(SentimentClassifier, "predict", fail)
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.post("/predict", json={"text": "avis"})
    assert response.status_code == 500
    assert "private" not in response.text
