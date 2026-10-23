"""Tests de la page Streamlit avec la session HTTP remplacée."""
from pathlib import Path

import httpx
from streamlit.testing.v1 import AppTest

from ui import client

ROOT = Path(__file__).resolve().parents[1]
APP_PATH = ROOT / "ui" / "app.py"


class FakeResponse:
    def __init__(self, status_code: int, payload: object):
        self.status_code = status_code
        self.payload = payload

    def json(self) -> object:
        return self.payload


class FakeSession:
    def close(self) -> None:
        pass

    def get(self, _: str) -> FakeResponse:
        return FakeResponse(
            200,
            {
                "status": "ok",
                "model": "tfidf-logreg",
                "artifact": "models/sentiment.joblib",
            },
        )

    def post(self, _: str, *, json: dict[str, str]) -> FakeResponse:
        text = json["text"]
        if not text.strip():
            return FakeResponse(422, {"detail": []})
        if "xqzvb" in text:
            return FakeResponse(
                200,
                {"label": "INDETERMINE", "score": 0.5162},
            )
        if "cassé" in text:
            return FakeResponse(200, {"label": "NEGATIVE", "score": 0.75})
        return FakeResponse(200, {"label": "POSITIVE", "score": 0.78})


def run_page(monkeypatch):
    monkeypatch.setattr(client, "creer_session", FakeSession)
    return AppTest.from_file(str(APP_PATH)).run()


def test_page_shows_api_status_and_both_tabs(monkeypatch):
    page = run_page(monkeypatch)
    assert not page.exception
    assert any("API prête" in caption.value for caption in page.caption)
    assert [tab.label for tab in page.tabs] == ["Un avis", "Un fichier d'avis"]


def test_page_shows_positive_verdict_and_confidence(monkeypatch):
    page = run_page(monkeypatch)
    page.text_area[0].set_value("avis positif")
    page.button[0].click()
    page.run()
    assert page.metric[0].label == "Avis positif"
    assert page.metric[0].value == "78%"


def test_page_explains_abstention(monkeypatch):
    page = run_page(monkeypatch)
    page.text_area[0].set_value("xqzvb wlkptr grombu")
    page.button[0].click()
    page.run()
    assert page.metric[0].label.startswith("Je ne sais pas")
    assert any("humain doit trancher" in item.value for item in page.info)


def test_page_displays_refusal_message(monkeypatch):
    page = run_page(monkeypatch)
    page.text_area[0].set_value("   ")
    page.button[0].click()
    page.run()
    assert page.warning[0].value == client.REFUS


def test_page_reports_api_unavailable(monkeypatch):
    class UnavailableSession:
        def get(self, _: str) -> FakeResponse:
            raise httpx.ConnectError("private connection detail")

        def close(self) -> None:
            pass

    monkeypatch.setattr(client, "creer_session", UnavailableSession)
    page = AppTest.from_file(str(APP_PATH)).run()
    assert any("API injoignable" in item.value for item in page.error)
