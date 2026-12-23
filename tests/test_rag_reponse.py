"""Sortie JSON du RAG : réparation de la forme et relance (sans modèle ni réseau)."""
import json
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from rag.schemas import (
    EXTRAIT_MAX,
    RagAnswer,
    reparer_brouillon,
    schema_generation,
)

CITATION = {"source": "TP7.md", "section": "S", "extrait": "ollama pull qwen2.5:3b"}


def brouillon(**champs):
    base = {"reponse": "Oui.", "citations": [CITATION], "confiance": 0.8, "hors_corpus": False}
    return {**base, **champs}


def valider(objet, dernier=False):
    return RagAnswer.model_validate(reparer_brouillon(objet, dernier))


def test_reponse_correcte_inchangee():
    assert valider(brouillon()).model_dump() == brouillon()


def test_extrait_trop_long_coupe():
    r = valider(brouillon(citations=[{**CITATION, "extrait": "a" * 900}]))
    assert len(r.citations[0].extrait) == EXTRAIT_MAX


@pytest.mark.parametrize(
    ("brute", "attendue"),
    [(0.8, 0.8), (85, 0.85), ("85 %", 0.85), ("0,7", 0.7), ("élevée", 0.0),
     (None, 0.0), (1.5, 0.0), (-1, 0.0), (500, 0.0), ("nan", 0.0)],
)
def test_confiance_ramenee_entre_0_et_1(brute, attendue):
    assert valider(brouillon(confiance=brute)).confiance == pytest.approx(attendue)


def test_abstention_avec_citations_reste_une_abstention():
    r = valider(brouillon(hors_corpus=True))
    assert r.hors_corpus and r.citations == []


def test_sans_citation_relance_puis_abstention():
    with pytest.raises(ValidationError):
        valider(brouillon(citations=[]))
    r = valider(brouillon(citations=[], confiance=0.9), dernier=True)
    assert r.hors_corpus and r.confiance <= 0.3


def test_citations_mal_formees_ignorees():
    r = valider(brouillon(citations=["texte", {"source": "x"}, CITATION]))
    assert len(r.citations) == 1


def test_reponse_absente_toujours_refusee():
    with pytest.raises(ValidationError):
        valider(brouillon(reponse=None), dernier=True)


class FauxLLM:
    def __init__(self, *sorties):
        self.sorties, self.modes = list(sorties), []

    def chat(self, system, user, *, json_mode=False):
        self.modes.append(json_mode)
        return self.sorties.pop(0)


def demander(llm):
    pytest.importorskip("openai")
    from rag.structured import ask_structured
    return ask_structured(llm, RagAnswer, "s", "u", reparer=reparer_brouillon)


def test_json_entoure_de_texte_accepte_du_premier_coup():
    llm = FauxLLM(f"Voici :\n```json\n{json.dumps(brouillon())}\n```\nVoilà.")
    assert demander(llm).reponse == "Oui."
    assert llm.modes[0]["title"] == "RagAnswer"          # le schéma est transmis au serveur


def test_schema_envoye_rend_les_citations_obligatoires():
    schema = schema_generation(["b.md", "a.md", "a.md"])
    assert set(schema["required"]) == {"reponse", "citations", "confiance", "hors_corpus"}
    assert schema["$defs"]["Citation"]["properties"]["source"]["enum"] == ["a.md", "b.md"]
    assert "minItems" not in schema["properties"]["citations"]      # l'abstention reste possible


def test_citation_oubliee_exigee_a_la_relance():
    pytest.importorskip("openai")
    from rag.structured import ask_structured
    llm = FauxLLM(json.dumps(brouillon(citations=[])), json.dumps(brouillon()))
    r = ask_structured(
        llm, RagAnswer, "s", "u", reparer=reparer_brouillon,
        schemas=[schema_generation(["TP7.md"]), schema_generation(["TP7.md"], True)],
    )
    assert not r.hors_corpus and len(r.citations) == 1
    assert llm.modes[1]["properties"]["citations"]["minItems"] == 1


def test_relance_apres_un_json_coupe():
    llm = FauxLLM('{"reponse": "Oui', json.dumps(brouillon()))
    assert demander(llm).citations and len(llm.modes) == 2


def test_deux_sorties_inutilisables_levent_une_erreur():
    with pytest.raises(ValidationError):
        demander(FauxLLM("non", "toujours pas"))


def test_repli_si_le_serveur_refuse_les_schemas():
    openai = pytest.importorskip("openai")
    import httpx

    from llm.client import LLMClient
    formats = []

    def create(**kw):
        formats.append(kw["extra_body"]["response_format"]["type"])
        if formats[-1] == "json_schema":
            reponse = httpx.Response(400, request=httpx.Request("POST", "http://localhost"))
            raise openai.BadRequestError("refus", response=reponse, body=None)
        message = SimpleNamespace(content="{}")
        return SimpleNamespace(usage=None, choices=[SimpleNamespace(message=message)])

    llm = LLMClient()
    llm._client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    assert llm.chat("s", "u", json_mode={"type": "object"}) == "{}"
    assert formats == ["json_schema", "json_object"]
