"""Sélection et promotion du meilleur modèle MLflow."""
from __future__ import annotations

import sys
from pathlib import Path

import mlflow
import yaml
from mlflow import MlflowClient

ROOT = Path(__file__).resolve().parents[1]


def promouvoir(min_f1: float) -> int:
    experiment = mlflow.get_experiment_by_name("sentiment-app")
    if experiment is None:
        print("Refusé : aucune expérience sentiment-app")
        return 1
    runs = mlflow.search_runs(
        experiment_ids=[experiment.experiment_id],
        filter_string="attributes.status = 'FINISHED'",
        order_by=["metrics.f1_macro DESC"],
        max_results=1,
    )
    if runs.empty:
        print("Refusé : aucun run terminé")
        return 1
    run = runs.iloc[0]
    score = float(run["metrics.f1_macro"])
    run_id = str(run["run_id"])
    if score < min_f1:
        print(f"Refusé : F1 {score:.4f} < seuil {min_f1:.2f} (run {run_id})")
        return 1
    source = f"runs:/ {run_id}/model".replace(" ", "")
    model_version = mlflow.register_model(source, "sentiment")
    client = MlflowClient()
    client.set_registered_model_alias("sentiment", "champion", model_version.version)
    print(f"Promu : version {model_version.version} (F1 {score:.4f}, run {run_id})")
    return 0


def main() -> int:
    params = yaml.safe_load((ROOT / "params.yaml").read_text(encoding="utf-8"))
    return promouvoir(float(params["promote"]["min_f1"]))


if __name__ == "__main__":
    raise SystemExit(main())
