"""Mesure le compromis entre exactitude et abstention sur le jeu de test."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

THRESHOLDS = (0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95)


def measure_thresholds(frame: pd.DataFrame) -> pd.DataFrame:
    from src.predict import predict

    _, texts, _, expected = train_test_split(
        frame["review"],
        frame["label"],
        test_size=0.2,
        random_state=42,
        stratify=frame["label"],
    )
    predictions = [predict(text) for text in texts]
    rows: list[dict[str, float | int]] = []
    for threshold in THRESHOLDS:
        answered = [
            (truth, result["label"])
            for truth, result in zip(expected, predictions, strict=True)
            if result["score"] >= threshold
        ]
        labels = [truth for truth, _ in answered]
        outputs = [label for _, label in answered]
        rows.append(
            {
                "seuil": threshold,
                "répond à": len(answered),
                "part": round(100 * len(answered) / len(expected), 1),
                "exactitude": (
                    round(float(accuracy_score(labels, outputs)), 3)
                    if answered
                    else 0.0
                ),
                "erreurs": sum(truth != output for truth, output in answered),
                "vers un humain": len(expected) - len(answered),
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    from src.train import load_demo

    print(measure_thresholds(load_demo()).to_string(index=False))


if __name__ == "__main__":
    main()
