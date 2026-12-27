import joblib
import numpy as np
from fastapi.testclient import TestClient


class FakeModel:
    def predict_proba(self, texts):
        return np.full((len(texts), 6), 0.1)


def test_api(monkeypatch):
    monkeypatch.setattr(joblib, "load", lambda path: FakeModel())
    from toxiguard.api.main import app

    client = TestClient(app)
    good = client.post("/predict", json={"text": "hello"})
    assert good.status_code == 200
    assert len(good.json()) == 6
    assert client.post("/predict", json={"text": ""}).status_code == 422
    batch = client.post("/predict_batch", json={"texts": ["a", "b"]})
    assert len(batch.json()) == 2
    assert client.get("/health").status_code == 200