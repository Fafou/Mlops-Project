import runpy

import matplotlib
import mlflow
import pandas as pd
import pytest
from prefect.testing.utilities import prefect_test_harness

from toxiguard import config
from toxiguard.data import load
from toxiguard.models import train


def fake_data():
    rows = []
    for i in range(20000):
        bad = int(i % 10 == 0)
        text = f"you stupid idiot {i % 50}!" if bad else f"thank you for this nice work {i % 50}"
        rows.append({"comment_text": text, **{label: bad for label in config.LABELS}})
    return pd.DataFrame(rows)


def test_full_pipeline(tmp_path, monkeypatch):
    matplotlib.use("Agg")
    csv = tmp_path / "train.csv"
    fake_data().to_csv(csv, index=False)
    df = load.load_jigsaw(csv)

    for module in (train, config):
        monkeypatch.setattr(module, "MODELS_DIR", tmp_path)
        monkeypatch.setattr(module, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(config, "RAW_DIR", tmp_path)
    monkeypatch.setattr(load, "load_jigsaw", lambda: df)
    monkeypatch.setattr(train, "load_jigsaw", lambda: df)
    mlflow.set_tracking_uri((tmp_path / "mlruns").as_uri())

    assert train.main(max_features=500, c=4.0)["roc_auc_macro"] > 0.9
    assert (tmp_path / "reports" / "metrics.json").exists()
    with prefect_test_harness():
        runpy.run_module("toxiguard.drift_check")
    runpy.run_module("toxiguard.models.compare")
    assert (tmp_path / "reports" / "metrics.prom").exists()


def test_missing_columns(tmp_path):
    csv = tmp_path / "bad.csv"
    pd.DataFrame({"comment_text": ["a"]}).to_csv(csv, index=False)
    with pytest.raises(ValueError):
        load.load_jigsaw(csv)
