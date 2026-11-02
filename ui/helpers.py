"""Fonctions testables de préparation et de résumé des prédictions."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
MODEL_PATH = ROOT / "models" / "sentiment.joblib"
SEUIL_INCERTITUDE = 0.60
Predictor = Callable[[str], dict[str, str | float]]


def charger_predicteur() -> Predictor:
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            "models/sentiment.joblib absent : lancez d'abord python src/train.py"
        )
    from sentiment_app.predict import predict

    return predict


def classer(texte: str, predicteur: Predictor) -> dict[str, str | float | bool]:
    if not isinstance(texte, str) or not texte.strip():
        raise ValueError("texte vide")
    resultat = dict(predicteur(texte))
    score = float(resultat["score"])
    if not 0.0 <= score <= 1.0:
        raise ValueError("la confiance doit être comprise entre 0 et 1")
    incertain = score < SEUIL_INCERTITUDE
    resultat["verdict"] = "à vérifier" if incertain else str(resultat["label"])
    resultat["incertain"] = incertain
    return resultat


def predire_lot(
    df: pd.DataFrame,
    predicteur: Predictor,
    colonne: str = "review",
) -> pd.DataFrame:
    if colonne not in df.columns:
        raise KeyError(f"colonne '{colonne}' absente du fichier")
    textes = df[colonne].fillna("").astype(str).str.strip()
    exploitable = textes != ""
    if not exploitable.any():
        raise ValueError("aucun avis exploitable dans le fichier")
    sortie = df.loc[exploitable].copy()
    resultats = [classer(texte, predicteur) for texte in textes.loc[exploitable]]
    sortie["prediction"] = [str(resultat["label"]) for resultat in resultats]
    sortie["confiance"] = [round(float(resultat["score"]), 3) for resultat in resultats]
    sortie["verdict"] = [str(resultat["verdict"]) for resultat in resultats]
    return sortie


def resumer(df: pd.DataFrame) -> dict[str, int | float]:
    negatifs = int((df["prediction"] == "negative").sum())
    a_verifier = int((df["verdict"] == "à vérifier").sum())
    total = len(df)
    return {
        "total": total,
        "negatifs": negatifs,
        "part_negatifs": round(100 * negatifs / total, 1) if total else 0.0,
        "a_verifier": a_verifier,
        "confiance_moyenne": round(float(df["confiance"].mean()), 3) if total else 0.0,
    }
