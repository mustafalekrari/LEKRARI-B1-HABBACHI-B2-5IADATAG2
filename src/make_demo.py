"""Génération déterministe du jeu d'avis de démonstration."""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "demo_reviews.csv"
SAMPLE_NEGATIVE = (
    "Produit cassé à l'arrivée et aucune réponse du service client."
)

POSITIVE = [
    "La livraison est rapide et le produit est excellent.",
    "Très bonne qualité, je recommande cet achat.",
    "Le service est impeccable et l'équipe est très aimable.",
    "Produit conforme, pratique et facile à utiliser.",
    "Une excellente expérience, tout fonctionne parfaitement.",
    "Le rapport qualité prix est remarquable.",
    "Emballage soigné et livraison dans les délais.",
    "Application simple, utile et agréable au quotidien.",
    "Je suis satisfait, le résultat dépasse mes attentes.",
    "Produit fiable, efficace et parfaitement fini.",
]

NEGATIVE = [
    "La livraison est en retard et le produit est cassé.",
    "Très mauvaise qualité, je déconseille cet achat.",
    "Le service est décevant et l'équipe est injoignable.",
    "Produit non conforme, compliqué et impossible à utiliser.",
    "Une expérience pénible, rien ne fonctionne correctement.",
    "Le rapport qualité prix est vraiment mauvais.",
    "Emballage abîmé et livraison hors délai.",
    "Application instable, inutile et désagréable au quotidien.",
    "Je suis déçu, le résultat est bien en dessous des attentes.",
    "Produit peu fiable, inefficace et mal fini.",
]

NEUTRAL_POSITIVE = [
    "Le produit est correct et répond aux attentes habituelles.",
    "La commande est arrivée comme prévu, aucun problème à signaler.",
    "L'application fait le travail et reste facile à prendre en main.",
]

NEUTRAL_NEGATIVE = [
    "Le produit est correct mais ne répond pas à toutes les attentes.",
    "La commande est arrivée, l'emballage est abîmé.",
    "L'application fait le travail mais reste difficile à prendre en main.",
]


def make_reviews() -> pd.DataFrame:
    """Construit 290 avis déterministes avec 145 exemples de chaque classe."""
    rows: list[dict[str, str]] = []
    for index in range(80):
        rows.append(
            {
                "review": f"{POSITIVE[index % len(POSITIVE)]} Référence {index:03d}.",
                "label": "positive",
            }
        )
        rows.append(
            {
                "review": (
                    SAMPLE_NEGATIVE
                    if index == 0
                    else f"{NEGATIVE[index % len(NEGATIVE)]} Référence {index:03d}."
                ),
                "label": "negative",
            }
        )

    for index in range(20):
        rows.append(
            {
                "review": (
                    f"{POSITIVE[index % len(POSITIVE)]} "
                    f"Mais finalement {NEGATIVE[(index + 3) % len(NEGATIVE)].lower()}"
                ),
                "label": "negative",
            }
        )
        rows.append(
            {
                "review": (
                    f"{NEGATIVE[index % len(NEGATIVE)]} "
                    f"Mais finalement {POSITIVE[(index + 3) % len(POSITIVE)].lower()}"
                ),
                "label": "positive",
            }
        )

    for index in range(30):
        rows.append(
            {
                "review": (
                    f"{POSITIVE[index % len(POSITIVE)]} "
                    f"Mais finalement {NEGATIVE[(index + 3) % len(NEGATIVE)].lower()} "
                    "Au final, je reste satisfait."
                ),
                "label": "positive",
            }
        )
        rows.append(
            {
                "review": (
                    f"{NEGATIVE[index % len(NEGATIVE)]} "
                    f"Mais finalement {POSITIVE[(index + 3) % len(POSITIVE)].lower()} "
                    "Au final, je reste déçu."
                ),
                "label": "negative",
            }
        )

    for index in range(15):
        rows.append(
            {
                "review": (
                    f"{NEUTRAL_POSITIVE[index % len(NEUTRAL_POSITIVE)]} "
                    f"Cas neutre {index:02d}."
                ),
                "label": "positive",
            }
        )
        rows.append(
            {
                "review": (
                    f"{NEUTRAL_NEGATIVE[index % len(NEUTRAL_NEGATIVE)]} "
                    f"Cas neutre {index:02d}."
                ),
                "label": "negative",
            }
        )

    return pd.DataFrame(rows, columns=["review", "label"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()

    reviews = make_reviews()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    reviews.to_csv(args.output, index=False, encoding="utf-8")
    print(f"{len(reviews)} avis écrits dans {args.output}")
    print(reviews["label"].value_counts().sort_index().to_string())


if __name__ == "__main__":
    main()
