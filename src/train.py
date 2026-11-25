"""Entraînement reproductible avec suivi MLflow."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
import yaml
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[1]
PREPARED = ROOT / "data" / "prepared"
MODEL_PATH = ROOT / "models" / "sentiment.joblib"
METRICS_PATH = ROOT / "models" / "metrics.json"


def construire_pipeline(ngram_max: int, min_df: int, seed: int) -> Pipeline:
    if ngram_max < 1:
        raise ValueError("ngram_max doit être supérieur ou égal à 1")
    if min_df < 1:
        raise ValueError("min_df doit être supérieur ou égal à 1")
    return Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, ngram_max), min_df=min_df)),
        ("classifier", LogisticRegression(max_iter=1000, random_state=seed)),
    ])


def entrainer(ngram_max: int, min_df: int, seed: int) -> tuple[float, str]:
    train = pd.read_csv(PREPARED / "train.csv")
    test = pd.read_csv(PREPARED / "test.csv")
    model = construire_pipeline(ngram_max, min_df, seed)
    model.fit(train["review"], train["label"])
    score = float(f1_score(test["label"], model.predict(test["review"]), average="macro"))

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    metrics = {
        "f1_macro": round(score, 4),
        "acceptance_threshold": 0.80,
        "accepted": score >= 0.80,
        "ngram_max": ngram_max,
        "min_df": min_df,
        "seed": seed,
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")

    tracking_uri = mlflow.get_tracking_uri()
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment("sentiment-app")
    with mlflow.start_run(run_name=f"tfidf-logreg-ngram{ngram_max}") as run:
        mlflow.log_params({
            "ngram_max": ngram_max,
            "min_df": min_df,
            "seed": seed,
        })
        mlflow.log_metric("f1_macro", score)
        mlflow.log_artifact(str(METRICS_PATH))
        mlflow.sklearn.log_model(model, name="model")
        run_id = run.info.run_id
    print(f"F1 macro (test) : {score:.4f} | run MLflow : {run_id}")
    return score, run_id


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ngram-max", type=int)
    parser.add_argument("--min-df", type=int)
    args = parser.parse_args()
    params = yaml.safe_load((ROOT / "params.yaml").read_text(encoding="utf-8"))
    ngram_max = args.ngram_max if args.ngram_max is not None else params["train"]["ngram_max"]
    min_df = args.min_df if args.min_df is not None else params["train"]["min_df"]
    entrainer(ngram_max, min_df, params["train"]["seed"])


if __name__ == "__main__":
    main()
