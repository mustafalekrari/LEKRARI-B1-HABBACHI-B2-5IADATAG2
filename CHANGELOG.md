# Journal des versions

Le numéro de version suit les TP : 0.N.0 à la fin du TP N. Chaque version publiée porte une étiquette Git `v0.N.0`.

## Non publié

- Images Docker de l'API et de l'interface, `docker-compose.yml` et test de réception.
- Interface Streamlit du RAG, son test et `ajouter_document.ps1`.
- `POST /v1/rag/ingest` accepte `{"vider": true}` pour reconstruire l'index.
- Corpus, questions d'évaluation et fichier piégé du dernier kit TP7 (59 passages), `RAG_SEUIL=0.65`.
- Tableau de bord Streamlit (`ui/tableau_de_bord.py`) et script `lancer_tout.sh`.
- Pipeline Kubeflow du TP8 dans `tp8/`, avec l'étape `signaler_refus`.
- Correction : erreur 502 de `/v1/rag/ask` sur des écarts de forme du modèle.

## 0.6.0 (TP6) : le paquet

- Pour celui qui installe : le dépôt est un paquet `sentiment-app` (roue `sentiment_app-0.6.0-py3-none-any.whl`) qui installe seul ses dépendances (FastAPI, uvicorn, Pydantic, scikit-learn 1.5, joblib) et fournit la commande `sentiment` (`--version`, `predict`, `serve`, `ui`). Le modèle n'est pas dans la roue : on indique son emplacement avec la variable `SENTIMENT_MODELE`.
- Pour celui qui développe : `predict.py` vit dans `sentiment_app/predict.py` (déplacé avec `git mv`, historique conservé) et `chemin_modele()` rend l'emplacement du modèle configurable. `src/predict.py` n'est plus qu'un fichier de compatibilité. `api/model.py` et `ui/helpers.py` importent `sentiment_app.predict` au lieu de `src.predict`. `pip install -e .` installe le paquet en mode éditable. La version est écrite à un seul endroit, `sentiment_app/__init__.py`.
- Pour la CI : une nouvelle étape « Roue installée hors du dépôt (TP6) » construit la roue, l'installe dans un environnement neuf et lance une prédiction avec `SENTIMENT_MODELE`.

## 0.5.0 (TP5) : l'interface

- Page Streamlit : un avis, ou un fichier d'avis ; le client HTTP traduit chaque réponse de l'API.

## 0.4.0 (TP4) : tests et qualité

- Contrat d'entrée testé, abstention `INDETERMINE`, jeu d'or, tests d'intégration, contrat typé, ruff, mypy, pre-commit.

## 0.3.0 (TP3) : l'API

- FastAPI : `/health`, `/predict`, contrat Pydantic ; la CI entraîne le modèle avant les tests.

## 0.2.0 (TP2) : le modèle

- TF-IDF et régression logistique ; les métriques sont versionnées, le modèle ne l'est pas.

## 0.1.0 (TP1) : le cadrage

- Environnement Python 3.11, structure du dépôt, trois fiches de cadrage, dépôt GitHub à deux auteurs.
