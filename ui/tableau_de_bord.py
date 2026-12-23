"""Tableau de bord : état des services, analyse de sentiment et assistant RAG.

Lancement, depuis la racine du dépôt :
    python -m streamlit run ui/tableau_de_bord.py
ou, pour démarrer aussi l'API et MLflow : bash lancer_tout.sh
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx
import streamlit as st

DOSSIER = Path(__file__).resolve().parent
sys.path.insert(0, str(DOSSIER.parent))

from ui import client  # noqa: E402

ADRESSES = {
    "sentiment": ("API sentiment", os.getenv("SENTIMENT_API_URL", "http://localhost:8000")),
    "rag": ("API RAG", os.getenv("API_URL", "http://localhost:8000")),
    "ollama": ("Ollama", os.getenv("OLLAMA_URL", "http://localhost:11434")),
    "mlflow": ("MLflow", os.getenv("MLFLOW_URL", "http://localhost:5001")),
}
ROUTES = {
    "sentiment": "/health",
    "rag": "/v1/rag/stats",
    "ollama": "/api/tags",
    "mlflow": "/health",
}
# La première question à l'API RAG charge le modèle d'embedding : quelques secondes.
DELAIS = {"sentiment": 5, "rag": 60, "ollama": 5, "mlflow": 5}


@dataclass(frozen=True)
class Etat:
    ok: bool
    message: str
    detail: str = ""


def interpreter(service: str, reponse: httpx.Response) -> Etat:
    """Traduit la réponse d'un service en une phrase pour sa carte."""
    if service == "sentiment" and reponse.status_code == 503:
        return Etat(False, "Modèle non chargé", "Lancez python src/train.py")
    if reponse.status_code != 200:
        return Etat(False, f"Erreur HTTP {reponse.status_code}")
    if service == "sentiment":
        return Etat(True, "Modèle chargé")
    if service == "mlflow":
        return Etat(True, "En marche")
    donnees = reponse.json()
    if service == "rag":
        detail = f"Modèle : {donnees['modele_llm']} · local : {'oui' if donnees['local'] else 'non'}"
        if not donnees["chunks"]:
            return Etat(False, "Index vide", "Lancez python -m rag.ingest")
        return Etat(True, f"{donnees['chunks']} chunks indexés", detail)
    noms = [m["name"] for m in donnees.get("models", [])]
    if not noms:
        return Etat(False, "Aucun modèle installé", "Lancez ollama pull qwen2.5:3b")
    return Etat(True, f"{len(noms)} modèle(s) installé(s)", "Modèles : " + ", ".join(noms))


def verifier(service: str, adresse: str) -> Etat:
    try:
        return interpreter(service, httpx.get(adresse + ROUTES[service], timeout=DELAIS[service]))
    except httpx.TimeoutException:
        return Etat(False, "Pas de réponse")
    except (httpx.HTTPError, httpx.InvalidURL):
        return Etat(False, "Injoignable")
    except (ValueError, KeyError, TypeError):
        return Etat(False, "Réponse inattendue")


@st.cache_data(ttl=15, show_spinner="Vérification des services...")
def verifier_tous(adresses: dict[str, str]) -> dict[str, Etat]:
    with ThreadPoolExecutor() as executeur:
        return dict(zip(adresses, executeur.map(verifier, adresses, adresses.values()), strict=True))


@st.cache_data(ttl=15, show_spinner=False)
def essais_mlflow(adresse: str) -> list[dict[str, Any]]:
    """Dernier essai de l'expérience sentiment-app pour chaque ngram_max."""
    api = f"{adresse}/api/2.0/mlflow"
    r = httpx.get(f"{api}/experiments/get-by-name", params={"experiment_name": "sentiment-app"}, timeout=10)
    if r.status_code != 200:
        return []
    r = httpx.post(f"{api}/runs/search", timeout=10, json={
        "experiment_ids": [r.json()["experiment"]["experiment_id"]],
        "filter": "attributes.status = 'FINISHED'",
        "order_by": ["attributes.start_time DESC"],
        "max_results": 100,
    })
    r.raise_for_status()
    essais: dict[int, dict[str, Any]] = {}
    for run in r.json().get("runs", []):
        params = {p["key"]: p["value"] for p in run["data"].get("params", [])}
        scores = {m["key"]: m["value"] for m in run["data"].get("metrics", [])}
        if "ngram_max" in params and "f1_macro" in scores:
            n = int(params["ngram_max"])
            essais.setdefault(n, {
                "essai": run["info"].get("run_name", ""), "ngram_max": n,
                "F1 macro": round(scores["f1_macro"], 4),
            })
    return sorted(essais.values(), key=lambda e: e["F1 macro"], reverse=True)


def adresse(service: str) -> str:
    return st.session_state[f"adresse_{service}"].strip().rstrip("/")


def accueil() -> None:
    st.set_page_config(page_title="Tableau de bord sentiment-app", layout="wide")
    adresses = {service: adresse(service) for service in ADRESSES}

    st.title("Tableau de bord sentiment-app")
    st.caption("Deux interfaces sur la même API : l'analyse de sentiment (TP1 à TP6) "
               "et l'assistant RAG qui répond sur le cours (TP7).")

    titre, bouton = st.columns([5, 1], vertical_alignment="bottom")
    titre.subheader("État des services")
    if bouton.button("Actualiser", icon=":material/refresh:"):
        verifier_tous.clear()
        essais_mlflow.clear()

    etats = verifier_tous(adresses)
    for colonne, (service, etat) in zip(st.columns(len(etats)), etats.items(), strict=True):
        with colonne.container(border=True):
            st.markdown(f"**{ADRESSES[service][0]}**")
            st.caption(f"[{adresses[service]}]({adresses[service]}) · GET {ROUTES[service]}")
            if etat.ok:
                st.success(etat.message, icon=":material/check_circle:")
            else:
                st.error(etat.message, icon=":material/error:")
            if etat.detail:
                st.caption(etat.detail)

    st.subheader("Les deux interfaces")
    gauche, droite = st.columns(2)
    with gauche.container(border=True):
        st.markdown("#### Analyse de sentiment")
        st.write("Un avis ou un fichier CSV d'avis : verdict positif, négatif ou indéterminé, "
                 "avec la confiance du modèle.")
        st.page_link(PAGE_SENTIMENT, label="Ouvrir l'analyse de sentiment", icon=":material/arrow_forward:")
    with droite.container(border=True):
        st.markdown("#### Assistant RAG du cours")
        st.write("Une question sur le cours : réponse citée ou abstention, avec les passages "
                 "retrouvés et les citations vérifiées par le code.")
        st.page_link(PAGE_RAG, label="Ouvrir l'assistant RAG", icon=":material/arrow_forward:")

    st.subheader("Comparaison des modèles")
    if not etats["mlflow"].ok:
        st.info(f"MLflow est arrêté. Lancez : mlflow ui --port {adresses['mlflow'].rsplit(':', 1)[-1]}")
        return
    try:
        essais = essais_mlflow(adresses["mlflow"])
    except (httpx.HTTPError, ValueError, KeyError):
        st.warning("Impossible de lire les essais dans MLflow.")
        return
    if not essais:
        st.info("Aucun essai enregistré. Lancez : python src/train.py --ngram-max 1")
        return
    st.dataframe(essais, hide_index=True, use_container_width=True, column_config={
        "F1 macro": st.column_config.ProgressColumn(
            "F1 macro", min_value=0.0, max_value=1.0, format="%.4f"),
    })
    st.caption(f"Meilleur essai : {essais[0]['essai']}. Dernier essai de chaque réglage, "
               "lu dans l'expérience MLflow « sentiment-app ». Seuil de promotion : 0,80.")


PAGE_ACCUEIL = st.Page(accueil, title="Accueil", icon=":material/home:", default=True)
PAGE_SENTIMENT = st.Page(DOSSIER / "app.py", title="Sentiment", icon=":material/sentiment_satisfied:", url_path="sentiment")
PAGE_RAG = st.Page(DOSSIER / "rag_app.py", title="Assistant RAG", icon=":material/menu_book:", url_path="assistant-rag")

page = st.navigation([PAGE_ACCUEIL, PAGE_SENTIMENT, PAGE_RAG])

# Les valeurs viennent des champs du menu, déjà à jour au début de chaque exécution.
for cle, (_, defaut) in ADRESSES.items():
    st.session_state.setdefault(f"adresse_{cle}", defaut)
client.API_URL = adresse("sentiment")

# La page d'abord : set_page_config doit être sa première commande Streamlit.
page.run()

with st.sidebar.expander("Adresses des services", icon=":material/settings:"):
    for cle, (nom, _) in ADRESSES.items():
        st.text_input(nom, key=f"adresse_{cle}")
