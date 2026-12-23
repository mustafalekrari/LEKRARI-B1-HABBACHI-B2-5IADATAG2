# Docker et interface du RAG : mode d'emploi

Commandes PowerShell, à la racine du dépôt, avec `(.venv)` actif.

## 1. API et interface de sentiment avec Docker

Docker Desktop doit être lancé. Le modèle est monté depuis `models/` : il faut donc l'entraîner d'abord.

```powershell
python src\prepare.py tests\fixtures\training_reviews.csv
python src\train.py
docker compose up -d --build --wait
python scripts\smoke_test.py          # attendu : 7/7
docker compose down
```

- API : http://localhost:8000/docs ; interface : http://localhost:8501
- Si `api` reste `unhealthy`, `models\sentiment.joblib` est absent.
- MLflow (facultatif) : `docker compose --profile tracking up -d mlflow`, puis http://localhost:5000
- Le RAG n'est pas dans l'image (PyTorch l'alourdirait de plusieurs Go) : `/v1/rag/*` y répond 503.

## 2. RAG local et son interface

Prérequis : `python verif_tp7.py` affiche 7/7. Arrêter d'abord Docker (`docker compose down`), qui occupe le port 8000.

```powershell
python -m rag.ingest
uvicorn api.main:app --port 8000                              # terminal 1
python -m streamlit run ui\rag_app.py --server.port 8502      # terminal 2
python scripts\tester_rag_app.py --sans-llm                   # terminal 3
python scripts\tester_rag_app.py                              # avec le modèle
```

`ajouter_document.ps1` ajoute, remplace ou retire un document du corpus en ligne de commande.
L'onglet « Corpus » écrit sur le disque : ne pas exposer cette interface hors de `localhost`.

## 3. L'erreur 502 de `/v1/rag/ask`

L'API refusait toute la réponse pour un simple écart de forme du modèle : extrait de plus de
300 caractères, confiance donnée en pourcentage, texte autour du JSON, citations dans une abstention.

- Le schéma JSON est transmis à Ollama, qui contraint la génération (repli sur le mode JSON simple).
- `reparer_brouillon` corrige la forme avant la validation Pydantic. Le contenu n'est pas modifié,
  et `verifier_citations` rejette toujours les citations absentes des passages.
- Une réponse sans citation après deux essais devient une abstention.
- `LLM_MAX_TOKENS` passe de 512 à 800 pour éviter un JSON coupé : à reporter dans un `.env` existant.

Une vraie sortie inutilisable donne toujours une erreur 502. Si elle persiste, agrandir la fenêtre de
contexte d'Ollama : quitter Ollama, puis `$env:OLLAMA_CONTEXT_LENGTH = "8192"; ollama serve`.
