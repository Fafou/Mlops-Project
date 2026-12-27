"""API ToxiGuard : recoit un commentaire et renvoie ses scores."""

import joblib
from fastapi import FastAPI
from pydantic import BaseModel, Field

from toxiguard.config import LABELS, MODELS_DIR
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