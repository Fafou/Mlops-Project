"""API ToxiGuard : reçoit un commentaire et renvoie ses scores de toxicité."""

import os
import time

from fastapi import FastAPI, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse

from toxiguard.api.inference import ToxicityModel
from toxiguard.api.schemas import Comment, Comments, Health, Metadata, Prediction, Visualization, WordWeight
from toxiguard.config import LABELS, ROOT_DIR
from toxiguard.data.preprocess import clean_text

THRESHOLD = float(os.getenv("THRESHOLD", "0.5"))

app = FastAPI(
    title="ToxiGuard",
    description="Détection de commentaires toxiques (6 étiquettes Jigsaw).",
    version="1.1.0",
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
model = ToxicityModel()


def require_model() -> None:
    if not model.loaded:
        detail = "Modèle non chargé : lancez `dvc pull` ou vérifiez MODEL_URI."
        raise HTTPException(status_code=503, detail=detail)


def clean_or_400(text: str) -> str:
    cleaned = clean_text(text)
    if not cleaned:
        detail = "Le texte est vide après nettoyage (seulement ponctuation/URL)."
        raise HTTPException(status_code=400, detail=detail)
    return cleaned


def to_prediction(proba, start: float) -> dict:
    scores = {label: round(float(p), 4) for label, p in zip(LABELS, proba)}
    return {
        "scores": scores,
        "flagged": any(p >= THRESHOLD for p in scores.values()),
        "threshold": THRESHOLD,
        "latency_ms": round((time.perf_counter() - start) * 1000, 2),
        "model_version": model.version,
    }


@app.get("/health", response_model=Health)
async def health():
    return {"status": "ok", "model_loaded": model.loaded, "model_version": model.version}


@app.get("/model/metadata", response_model=Metadata)
async def metadata():
    require_model()
    return {
        "name": "toxiguard",
        "version": model.version,
        "source": model.source,
        "labels": LABELS,
        "threshold": THRESHOLD,
        "params": model.params(),
        "metrics": model.metrics(),
    }


@app.post("/predict", response_model=Prediction)
async def predict(comment: Comment):
    require_model()
    start = time.perf_counter()
    cleaned = clean_or_400(comment.text)
    proba = await run_in_threadpool(model.predict_proba, [cleaned])
    return to_prediction(proba[0], start)


@app.post("/predict_batch", response_model=list[Prediction])
async def predict_batch(comments: Comments):
    require_model()
    start = time.perf_counter()
    cleaned = [clean_or_400(text) for text in comments.texts]
    proba = await run_in_threadpool(model.predict_proba, cleaned)
    return [to_prediction(row, start) for row in proba]


@app.post("/predict/visualize", response_model=Visualization)
async def predict_visualize(comment: Comment):
    require_model()
    start = time.perf_counter()
    cleaned = clean_or_400(comment.text)
    proba = await run_in_threadpool(model.predict_proba, [cleaned])
    try:
        words = await run_in_threadpool(model.explain, cleaned)
    except (AttributeError, IndexError, TypeError) as error:
        raise HTTPException(status_code=503, detail=f"Explication indisponible pour ce modèle : {error}")
    result = to_prediction(proba[0], start)
    result["words"] = [WordWeight(word=w, weight=v) for w, v in words]
    return result


@app.get("/metrics", response_class=PlainTextResponse)
async def metrics():
    path = ROOT_DIR / "reports" / "metrics.prom"
    if not path.exists():
        raise HTTPException(status_code=503, detail="Aucune métrique de dérive : lancez drift_check.")
    return path.read_text()
