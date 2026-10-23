"""Schémas des requêtes et réponses de l'API."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

SentimentLabel = Literal["POSITIVE", "NEGATIVE", "INDETERMINE"]


class PredictionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1, max_length=2000)

    @field_validator("text")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("le texte ne peut pas être vide ou composé d'espaces")
        return value


class PredictionResponse(BaseModel):
    label: SentimentLabel
    score: float = Field(ge=0.0, le=1.0)


class HealthResponse(BaseModel):
    status: Literal["ok"]
    model: str
    artifact: str
