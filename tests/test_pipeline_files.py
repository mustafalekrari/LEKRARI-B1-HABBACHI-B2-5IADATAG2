from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_dvc_pipeline_matches_params():
    dvc = yaml.safe_load((ROOT / "dvc.yaml").read_text(encoding="utf-8"))
    params = yaml.safe_load((ROOT / "params.yaml").read_text(encoding="utf-8"))
    assert "prepare" in dvc["stages"]
    assert "train" in dvc["stages"]
    assert params["train"]["ngram_max"] >= 1
    assert params["train"]["min_df"] >= 1


def test_mlproject_matches_python_env():
    mlproject = (ROOT / "MLproject").read_text(encoding="utf-8")
    python_env = yaml.safe_load((ROOT / "python_env.yaml").read_text(encoding="utf-8"))
    assert "ngram_max" in mlproject
    assert python_env["python"] == "3.11"
