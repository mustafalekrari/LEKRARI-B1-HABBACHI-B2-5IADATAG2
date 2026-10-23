"""Tests des traductions HTTP consommées par l'interface."""
from __future__ import annotations

from pathlib import Path

import httpx
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from api.main import app
from ui import client

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "sentiment.joblib"

class FakeResponse:
    def __init__(self, status_code: int, payload: object):
        self.status_code = status_code
        self._payload = payload

    def json(self) -> object:
        return self._payload


class FakeSession:
    def __init__(
        self,
        *,
        get_response: FakeResponse | None = None,
        post_responses: list[FakeResponse] | None = None,
        error: httpx.RequestError | None = None,
    ):
        self.get_response = get_response or FakeResponse(
            200,
            {
                "status": "ok",
                "model": "tfidf-logreg",
                "artifact": "models/sentiment.joblib",
            },
        )
        self.post_responses = post_responses or [
            FakeResponse(200, {"label": "POSITIVE", "score": 0.78})
        ]
        self.error = error
        self.post_count = 0

    def get(self, _: str) -> FakeResponse:
        if self.error is not None:
            raise self.error
        return self.get_response

    def post(self, _: str, *, json: object) -> FakeResponse:
        if self.error is not None:
            raise self.error
        response = self.post_responses[self.post_count]
        self.post_count += 1
        return response


def test_health_translates_api_status():
    response = client.sante(FakeSession())
    assert response.ok
    assert response.message == "tfidf-logreg (models/sentiment.joblib)"


def test_prediction_translates_verdict_and_confidence():
    response = client.predire(FakeSession(), "avis positif")
    assert response.ok
    assert response.label == "POSITIVE"
    assert response.score == 0.78


def test_http_validation_error_becomes_a_clear_refusal():
    session = FakeSession(post_responses=[FakeResponse(422, {"detail": []})])
    response = client.predire(session, "   ")
    assert not response.ok
    assert response.message == client.REFUS


def test_missing_model_error_is_translated():
    session = FakeSession(get_response=FakeResponse(503, {"detail": "private"}))
    response = client.sante(session)
    assert response.message == client.SANS_MODELE


def test_unreachable_api_is_translated():
    error = httpx.ConnectError("private connection detail")
    response = client.predire(FakeSession(error=error), "avis")
    assert response.message == client.INJOIGNABLE


def test_invalid_api_payload_is_not_displayed_as_a_verdict():
    session = FakeSession(post_responses=[FakeResponse(200, {"label": "UNKNOWN"})])
    response = client.predire(session, "avis")
    assert not response.ok
    assert response.message == client.REPONSE_INVALIDE


def test_batch_prediction_and_summary_count_all_labels():
    session = FakeSession(
        post_responses=[
            FakeResponse(200, {"label": "POSITIVE", "score": 0.78}),
            FakeResponse(200, {"label": "NEGATIVE", "score": 0.75}),
            FakeResponse(200, {"label": "INDETERMINE", "score": 0.52}),
        ]
    )
    responses = client.predire_lot(session, ["bon", "mauvais", "inconnu"])
    assert client.resumer(responses) == {
        "INDETERMINE": 1,
        "NEGATIVE": 1,
        "POSITIVE": 1,
    }


@pytest.mark.skipif(not MODEL_PATH.is_file(), reason="modèle régénérable absent en CI")
def test_example_csv_matches_the_expected_six_review_summary():
    frame = pd.read_csv(ROOT / "data" / "avis_exemple.csv")
    with TestClient(app) as session:
        responses = client.predire_lot(session, frame["text"].tolist())
    assert len(responses) == 6
    assert client.resumer(responses) == {
        "INDETERMINE": 1,
        "NEGATIVE": 2,
        "POSITIVE": 3,
    }
