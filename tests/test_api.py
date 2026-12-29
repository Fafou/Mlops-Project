import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from toxiguard.api import main
from toxiguard.config import LABELS
from toxiguard.models.pipeline import build_pipeline


class FakeModel:
    def predict_proba(self, texts):
        return np.full((len(texts), 6), 0.1)


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(main.model, "pipeline", FakeModel())
    monkeypatch.setattr(main.model, "version", "test")
    return TestClient(main.app)


def test_health(client):
    body = client.get("/health").json()
    assert body == {"status": "ok", "model_loaded": True, "model_version": "test"}


def test_predict(client):
    response = client.post("/predict", json={"text": "hello"})
    assert response.status_code == 200
    body = response.json()
    assert list(body["scores"]) == LABELS
    assert body["flagged"] is False
    assert body["latency_ms"] >= 0


def test_predict_errors(client):
    assert client.post("/predict", json={"text": ""}).status_code == 422
    assert client.post("/predict", json={"wrong": "x"}).status_code == 422
    assert client.post("/predict", json={"text": "!!! ???"}).status_code == 400


def test_predict_batch(client):
    response = client.post("/predict_batch", json={"texts": ["a", "b"]})
    assert response.status_code == 200
    assert len(response.json()) == 2
    assert client.post("/predict_batch", json={"texts": []}).status_code == 422


def test_model_missing_returns_503(client, monkeypatch):
    monkeypatch.setattr(main.model, "pipeline", None)
    assert client.get("/health").json()["model_loaded"] is False
    assert client.post("/predict", json={"text": "hello"}).status_code == 503
    assert client.get("/model/metadata").status_code == 503


def test_metadata(client):
    body = client.get("/model/metadata").json()
    assert body["labels"] == LABELS
    assert body["threshold"] == 0.5


def test_visualize_with_real_pipeline(client, monkeypatch):
    texts = ["you are a stupid idiot", "have a nice day", "stupid idiot loser", "thanks for the help"] * 5
    targets = pd.DataFrame({label: [1, 0, 1, 0] * 5 for label in LABELS})
    pipeline = build_pipeline(max_features=100).fit(texts, targets)
    monkeypatch.setattr(main.model, "pipeline", pipeline)

    response = client.post("/predict/visualize", json={"text": "You are STUPID!"})
    assert response.status_code == 200
    words = {item["word"]: item["weight"] for item in response.json()["words"]}
    assert words["stupid"] > 0


def test_visualize_unsupported_model(client):
    assert client.post("/predict/visualize", json={"text": "hello"}).status_code == 503
