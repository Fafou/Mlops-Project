"""Schémas Pydantic : validation stricte des entrées et des sorties de l'API."""

from typing import Annotated

from pydantic import BaseModel, Field

Text = Annotated[str, Field(min_length=1, max_length=5000)]


class Comment(BaseModel):
    text: Text


class Comments(BaseModel):
    texts: list[Text] = Field(min_length=1, max_length=100)


class Prediction(BaseModel):
    scores: dict[str, float]
    flagged: bool
    threshold: float
    latency_ms: float
    model_version: str


class WordWeight(BaseModel):
    word: str
    weight: float  # > 0 pousse vers "toxic", < 0 vers "non toxique"


class Visualization(Prediction):
    words: list[WordWeight]


class Health(BaseModel):
    status: str
    model_loaded: bool
    model_version: str


class Metadata(BaseModel):
    name: str
    version: str
    source: str
    labels: list[str]
    threshold: float
    params: dict[str, str]
    metrics: dict[str, float]
