"""Test de réception des services Docker Compose (aucune dépendance à installer).

    docker compose up -d --build --wait
    python scripts/smoke_test.py
    python scripts/smoke_test.py --api http://localhost:8000 --ui http://localhost:8501
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from typing import Any


def appeler(url: str, corps: dict[str, Any] | None = None) -> tuple[int, str]:
    """Code HTTP et texte de la réponse ; code 0 si le service est injoignable."""
    donnees = None if corps is None else json.dumps(corps).encode("utf-8")
    requete = urllib.request.Request(
        url, data=donnees, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(requete, timeout=10) as reponse:
            return reponse.status, reponse.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode("utf-8", "replace")
    except OSError as err:
        return 0, str(err)


def prediction_valide(texte: str) -> bool:
    try:
        r = json.loads(texte)
        return (
            r["label"] in {"POSITIVE", "NEGATIVE", "INDETERMINE"}
            and 0.0 <= r["score"] <= 1.0
        )
    except (ValueError, KeyError, TypeError):
        return False


def controler(api: str, ui: str) -> list[tuple[str, bool, str]]:
    resultats = []
    code, texte = appeler(f"{api}/health")
    resultats.append(("API saine et modèle chargé", code == 200, f"{code} {texte[:120]}"))
    code, texte = appeler(f"{api}/openapi.json")
    resultats.append(("documentation OpenAPI", code == 200 and "/predict" in texte, str(code)))
    for avis in ("Livraison rapide, très satisfait", "Produit cassé, service nul"):
        code, texte = appeler(f"{api}/predict", {"text": avis})
        ok = code == 200 and prediction_valide(texte)
        resultats.append((f"prédiction : {avis}", ok, f"{code} {texte[:120]}"))
    code, _ = appeler(f"{api}/predict", {"text": "   "})
    resultats.append(("texte vide refusé (422)", code == 422, str(code)))
    code, _ = appeler(f"{api}/predict", {})
    resultats.append(("champ absent refusé (422)", code == 422, str(code)))
    code, texte = appeler(f"{ui}/_stcore/health")
    resultats.append(("interface Streamlit saine", code == 200, f"{code} {texte[:60]}"))
    return resultats


def main(argv: list[str] | None = None) -> int:
    cli = argparse.ArgumentParser(description="Test de réception du TP6 Docker.")
    cli.add_argument("--api", default="http://localhost:8000")
    cli.add_argument("--ui", default="http://localhost:8501")
    args = cli.parse_args(argv)
    resultats = controler(args.api.rstrip("/"), args.ui.rstrip("/"))
    for nom, ok, detail in resultats:
        print(f"[{'OK   ' if ok else 'ECHEC'}] {nom}" + ("" if ok else f" -> {detail}"))
    reussis = sum(ok for _, ok, _ in resultats)
    print(f"\nRésultat : {reussis}/{len(resultats)}")
    return 0 if reussis == len(resultats) else 1


if __name__ == "__main__":
    sys.exit(main())
