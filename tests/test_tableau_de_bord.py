"""Tableau de bord : cartes d'état et page d'accueil, sans service réel."""
from pathlib import Path

import httpx
import pytest
from streamlit.testing.v1 import AppTest

PAGE = Path(__file__).resolve().parents[1] / "ui" / "tableau_de_bord.py"


def repondre(url, **_):
    requete = httpx.Request("GET", url)
    if url.endswith("/v1/rag/stats"):
        return httpx.Response(200, request=requete, json={"chunks": 59, "modele_llm": "qwen2.5:3b", "local": True})
    if url.endswith("/api/tags"):
        return httpx.Response(200, request=requete, json={"models": [{"name": "qwen2.5:3b"}]})
    if url.endswith("/experiments/get-by-name"):
        return httpx.Response(200, request=requete, json={"experiment": {"experiment_id": "1"}})
    return httpx.Response(200, request=requete, json={"status": "ok"})


def chercher(url, **_):
    runs = [{"info": {"run_name": f"ngram{n}"}, "data": {
        "params": [{"key": "ngram_max", "value": str(n)}],
        "metrics": [{"key": "f1_macro", "value": f1}]}} for n, f1 in ((2, 0.8964), (1, 0.9136), (1, 0.5))]
    return httpx.Response(200, request=httpx.Request("POST", url), json={"runs": runs})


@pytest.fixture(autouse=True)
def sans_cache():
    import streamlit as st

    from ui import client
    adresse = client.API_URL
    st.cache_data.clear()
    yield
    client.API_URL = adresse


def test_accueil_quand_tout_marche(monkeypatch):
    monkeypatch.setattr(httpx, "get", repondre)
    monkeypatch.setattr(httpx, "post", chercher)
    at = AppTest.from_file(str(PAGE), default_timeout=30).run()
    assert not at.exception
    assert at.title[0].value == "Tableau de bord sentiment-app"
    assert [s.value for s in at.success] == [
        "Modèle chargé", "59 chunks indexés", "1 modèle(s) installé(s)", "En marche"]
    tableau = at.dataframe[0].value
    assert list(tableau["F1 macro"]) == [0.9136, 0.8964]      # le dernier essai de chaque réglage


def test_accueil_quand_tout_est_arrete(monkeypatch):
    def panne(url, **_):
        raise httpx.ConnectError("refus")
    monkeypatch.setattr(httpx, "get", panne)
    at = AppTest.from_file(str(PAGE), default_timeout=30).run()
    assert not at.exception
    assert [e.value for e in at.error] == ["Injoignable"] * 4
