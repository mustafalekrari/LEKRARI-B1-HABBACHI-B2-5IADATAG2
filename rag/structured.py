"""Appel LLM avec sortie JSON validée par un schéma Pydantic, et relance ciblée."""
from __future__ import annotations

import json
from collections.abc import Callable
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

from llm.client import LLMClient

T = TypeVar("T", bound=BaseModel)
Reparation = Callable[[dict[str, Any], bool], dict[str, Any]]
BRUT_MAX = 1500          # la relance ne doit pas saturer la fenêtre de contexte du modèle

CONSIGNE_FORMAT = (
    "Réponds UNIQUEMENT par un objet JSON valide, sans texte autour, "
    "conforme au schéma suivant :\n{schema}"
)


def extraire_objet(brut: str) -> dict[str, Any] | None:
    """Premier objet JSON du texte, même entouré de ```json ou d'une phrase ; None sinon."""
    debut = brut.find("{")
    if debut < 0:
        return None
    try:
        objet, _ = json.JSONDecoder().raw_decode(brut[debut:])
    except json.JSONDecodeError:
        return None
    return objet if isinstance(objet, dict) else None


def ask_structured(
    llm: LLMClient,
    schema: type[T],
    system: str,
    user: str,
    *,
    essais: int = 2,
    reparer: Reparation | None = None,
    schemas: list[dict[str, Any]] | None = None,
) -> T:
    """Renvoie une instance validée de `schema`, ou lève la dernière erreur après `essais` tentatives.

    `reparer(objet, dernier_essai)` corrige la forme de l'objet avant la validation Pydantic.
    `schemas` : schéma JSON envoyé au serveur à chaque essai (le dernier sert pour les suivants).
    """
    schemas = schemas or [schema.model_json_schema()]
    system_complet = system + "\n\n" + CONSIGNE_FORMAT.format(
        schema=json.dumps(schemas[0], ensure_ascii=False)
    )
    message = user
    derniere_erreur: Exception | None = None
    for essai in range(1, essais + 1):
        # Le schéma est transmis au serveur : la génération elle-même est contrainte.
        brut = llm.chat(system_complet, message, json_mode=schemas[min(essai, len(schemas)) - 1])
        try:
            objet = extraire_objet(brut)
            if objet is None:
                return schema.model_validate_json(brut)      # lève l'erreur JSON détaillée
            if reparer is not None:
                objet = reparer(objet, essai == essais)
            return schema.model_validate(objet)
        except (ValidationError, ValueError) as err:
            derniere_erreur = err
            # Relance : on renvoie la sortie fautive et l'erreur, le modèle corrige.
            message = (
                f"{user}\n\nTa réponse précédente était invalide :\n{brut[:BRUT_MAX]}\n\n"
                f"Erreur de validation :\n{err}\n\nCorrige et renvoie uniquement le JSON."
            )
    assert derniere_erreur is not None
    raise derniere_erreur
