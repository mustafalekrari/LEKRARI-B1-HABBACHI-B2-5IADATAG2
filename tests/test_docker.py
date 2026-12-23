"""Cohérence des fichiers Docker avec le code (sans lancer Docker)."""
import tomllib
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[1]


def lignes(nom):
    texte = (RACINE / nom).read_text(encoding="utf-8")
    return {x.strip() for x in texte.splitlines() if x.strip() and x[0] != "#"}


def test_versions_identiques_a_pyproject():
    projet = tomllib.loads((RACINE / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert lignes("requirements-api.txt") == set(projet["dependencies"])
    assert lignes("requirements-ui.txt") == set(projet["optional-dependencies"]["ui"])


def test_les_sources_copiees_existent_et_passent_le_dockerignore():
    autorises = {x[1:] for x in lignes(".dockerignore") if x.startswith("!")}
    for fichier in ("Dockerfile", "ui/Dockerfile"):
        for ligne in lignes(fichier):
            if ligne.startswith("COPY ") and "--from" not in ligne:
                source = ligne.split()[1]
                assert (RACINE / source).exists() and source in autorises, source


def test_images_sans_root():
    for fichier in ("Dockerfile", "ui/Dockerfile"):
        assert "USER appuser" in lignes(fichier)


def test_compose_utilise_les_variables_lues_par_le_code():
    services = yaml.safe_load(
        (RACINE / "docker-compose.yml").read_text(encoding="utf-8")
    )["services"]
    assert services["api"]["environment"]["SENTIMENT_MODELE"] == "/models/sentiment.joblib"
    assert services["api"]["volumes"] == ["./models:/models:ro"]
    assert services["ui"]["environment"]["SENTIMENT_API_URL"] == "http://api:8000"
    assert services["ui"]["depends_on"]["api"]["condition"] == "service_healthy"
