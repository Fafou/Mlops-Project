"""API ToxiGuard : recoit un commentaire et renvoie ses scores."""

import joblib
from typing import Annotated
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

from toxiguard.config import LABELS, MODELS_DIR, ROOT_DIR
from toxiguard.data.preprocess import clean_text

app = FastAPI(title="ToxiGuard")
model = joblib.load(MODELS_DIR / "baseline.joblib")


class Comment(BaseModel):
    text: str = Field(min_length=1, max_length=5000)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(comment: Comment):
    proba = model.predict_proba([clean_text(comment.text)])[0]
    return {label: round(float(p), 4) for label, p in zip(LABELS, proba)}



@app.get("/metrics", response_class=PlainTextResponse)
def metrics():
    return (ROOT_DIR / "reports" / "metrics.prom").read_text()


class Comments(BaseModel):
    texts: list[Annotated[str, Field(min_length=1, max_length=5000)]] = Field(min_length=1, max_length=100)


@app.post("/predict_batch")
def predict_batch(comments: Comments):
    return [predict(Comment(text=text)) for text in comments.texts]