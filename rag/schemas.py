"""Schémas Pydantic v2 de la réponse du RAG."""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, model_validator

EXTRAIT_MAX = 300


class Citation(BaseModel):
    source: str = Field(description="Nom du fichier d'origine, ex. TP5_enonce.md")
    section: str = Field(default="", description="Titre de la section d'origine")
    extrait: str = Field(min_length=1, max_length=EXTRAIT_MAX, description="Passage recopié du contexte")


class RagAnswer(BaseModel):
    reponse: str = Field(min_length=1, description="Réponse en français, 1 à 5 phrases")
    citations: list[Citation] = Field(default_factory=list)
    confiance: float = Field(ge=0.0, le=1.0, description="0 = aucune, 1 = certaine")
    hors_corpus: bool = Field(default=False, description="Vrai si le contexte ne permet pas de répondre")

    @model_validator(mode="after")
    def coherence(self) -> "RagAnswer":
        """Une réponse dans le corpus doit citer ; une réponse hors corpus ne doit pas inventer de citation."""
        if not self.hors_corpus and not self.citations:
            raise ValueError("une réponse fondée sur le corpus doit comporter au moins une citation")
        if self.hors_corpus and self.citations:
            raise ValueError("une réponse hors corpus ne doit pas comporter de citation")
        return self


def schema_generation(sources: list[str], citation_exigee: bool = False) -> dict[str, Any]:
    """Schéma JSON envoyé au serveur pour contraindre la génération.

    Pydantic déclare facultatif tout champ qui a une valeur par défaut : un petit modèle en
    profite pour omettre `citations`. Ici tous les champs sont obligatoires, et la source ne
    peut être que l'un des documents retrouvés.
    """
    schema = RagAnswer.model_json_schema()
    citation = schema["$defs"]["Citation"]
    for objet in (schema, citation):
        objet["required"] = list(objet["properties"])
    if sources:
        citation["properties"]["source"]["enum"] = sorted(set(sources))
    if citation_exigee:
        schema["properties"]["citations"]["minItems"] = 1
    return schema


def _confiance(valeur: Any) -> float:
    """Ramène la confiance entre 0 et 1 ; une valeur illisible vaut 0 (jamais surestimée)."""
    try:
        nombre = float(str(valeur).strip().rstrip("%").replace(",", "."))
    except ValueError:
        return 0.0
    if 1.0 < nombre <= 100.0 and (nombre > 10.0 or "%" in str(valeur)):
        nombre /= 100.0             # « 85 » ou « 85 % » au lieu de 0.85
    return nombre if 0.0 <= nombre <= 1.0 else 0.0


def reparer_brouillon(objet: dict[str, Any], dernier_essai: bool) -> dict[str, Any]:
    """Corrige les écarts de FORME fréquents d'un petit modèle, sans rien inventer.

    - extrait trop long : coupé à EXTRAIT_MAX caractères ;
    - confiance en pourcentage ou illisible : ramenée entre 0 et 1 ;
    - abstention accompagnée de citations : l'abstention l'emporte ;
    - au dernier essai seulement, réponse sans citation : dégradée en abstention.

    Le contenu reste contrôlé ensuite : verifier_citations() rejette toute citation
    absente des passages.
    """
    citations = []
    brutes = objet.get("citations")
    for c in brutes if isinstance(brutes, list) else []:
        if not isinstance(c, dict):
            continue
        extrait = str(c.get("extrait") or "").strip()[:EXTRAIT_MAX]
        if extrait and c.get("source"):
            citations.append({
                "source": str(c["source"]).strip(),
                "section": str(c.get("section") or ""),
                "extrait": extrait,
            })

    hors_corpus = objet.get("hors_corpus", False)
    if isinstance(hors_corpus, str):
        hors_corpus = hors_corpus.strip().lower() in {"true", "vrai", "oui"}
    propre = {
        "reponse": objet.get("reponse"),
        "citations": citations,
        "confiance": _confiance(objet.get("confiance")),
        "hors_corpus": hors_corpus,
    }
    if hors_corpus:
        propre["citations"] = []
    elif not citations and dernier_essai and propre["reponse"]:
        propre.update(
            reponse=f"Je ne peux pas étayer de réponse à partir du cours : {propre['reponse']}",
            confiance=min(propre["confiance"], 0.3),
            hors_corpus=True,
        )
    return propre
