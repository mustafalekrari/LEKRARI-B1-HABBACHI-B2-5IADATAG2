#!/usr/bin/env bash
# Lance l'API, MLflow et le tableau de bord (macOS et Linux). Ctrl+C arrête les trois.
#     bash lancer_tout.sh
cd "$(dirname "$0")" || exit 1
[ -d .venv ] && source .venv/bin/activate

for port in 8000 5001 8501; do
  if lsof -nP -iTCP:$port -sTCP:LISTEN >/dev/null 2>&1; then
    echo "Le port $port est déjà utilisé. Arrêtez l'ancien programme (Ctrl+C dans sa fenêtre), ou :"
    echo "    kill \$(lsof -tnP -iTCP:$port -sTCP:LISTEN)"
    exit 1
  fi
done

[ -f .env ] || cp .env.rag.example .env
[ -f data/prepared/train.csv ] || python src/prepare.py tests/fixtures/training_reviews.csv || exit 1

echo "Essais MLflow manquants..."
manquants=$(python - 2>/dev/null <<'PY'
import mlflow
exp = mlflow.get_experiment_by_name("sentiment-app")
faits = set()
if exp:
    runs = mlflow.search_runs([exp.experiment_id], "attributes.status = 'FINISHED'")
    faits = set(runs["params.ngram_max"]) if "params.ngram_max" in runs else set()
print("ESSAIS", *[n for n in "132" if n not in faits])
PY
)
manquants=$(echo "$manquants" | sed -n 's/^ESSAIS *//p')
for n in $manquants; do python src/train.py --ngram-max "$n" 2>/dev/null | grep F1; done
# Le modèle servi reste celui de params.yaml.
if [ -n "$manquants" ] || [ ! -f models/sentiment.joblib ]; then python src/train.py 2>/dev/null | grep F1; fi

[ -d data/chroma ] || python -m rag.ingest || exit 1

trap 'kill $(jobs -p) 2>/dev/null' EXIT
trap 'exit 0' INT TERM
uvicorn api.main:app --port 8000 --log-level warning &
mlflow ui --port 5001 >mlflow_ui.log 2>&1 &
echo
echo "Tableau de bord : http://localhost:8501   (Ctrl+C ici pour tout arrêter)"
python -m streamlit run ui/tableau_de_bord.py --server.port 8501 --server.headless true
