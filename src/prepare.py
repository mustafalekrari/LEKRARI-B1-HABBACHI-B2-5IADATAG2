"""Nettoyage, dédoublonnage et découpage du jeu de données."""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import pandas as pd
import yaml
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]


def nettoyer(frame: pd.DataFrame) -> pd.DataFrame:
    frame = frame.dropna(subset=["review", "label"]).copy()
    frame["review"] = frame["review"].astype(str).str.strip()
    frame["label"] = frame["label"].astype(str).str.strip().str.lower()
    frame = frame[(frame["review"] != "") & frame["label"].isin({"positive", "negative"})]
    return frame.drop_duplicates(subset=["review"]).reset_index(drop=True)


def preparer(source: Path, destination: Path, test_size: float, seed: int) -> tuple[int, int]:
    frame = nettoyer(pd.read_csv(source))
    if len(frame) < 2:
        raise ValueError("Le jeu nettoyé doit contenir au moins deux avis")
    train, test = train_test_split(
        frame, test_size=test_size, random_state=seed, stratify=frame["label"]
    )
    destination.mkdir(parents=True, exist_ok=True)
    train.to_csv(destination / "train.csv", index=False)
    test.to_csv(destination / "test.csv", index=False)
    return len(train), len(test)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    params = yaml.safe_load((ROOT / "params.yaml").read_text(encoding="utf-8"))
    destination = ROOT / "data" / "prepared"
    train_count, test_count = preparer(
        args.source,
        destination,
        params["prepare"]["test_size"],
        params["prepare"]["seed"],
    )
    print(f"train : {train_count} avis, test : {test_count} avis")


if __name__ == "__main__":
    main()
