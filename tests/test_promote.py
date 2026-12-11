import json
from pathlib import Path

import mlflow
import pytest

from training import promote
from training.train import train

DATA_PATH = "data/heart.csv"


@pytest.mark.parametrize("invalid_score", [float("nan"), float("inf"), float("-inf")])
def test_gate_rejects_non_finite_metrics(invalid_score):
    metrics = dict(promote.MINIMUM_METRICS, roc_auc=invalid_score)
    assert promote.failed_checks(metrics) == ["roc_auc"]


@pytest.fixture
def temporary_mlflow(tmp_path, monkeypatch):
    data_path = str(Path(DATA_PATH).resolve())
    monkeypatch.chdir(tmp_path)
    mlflow.set_tracking_uri(f"sqlite:///{tmp_path.as_posix()}/mlflow.db")
    yield data_path
    mlflow.set_tracking_uri(None)


def test_good_model_is_promoted_and_exported(temporary_mlflow, tmp_path):
    run_id = train(temporary_mlflow)
    assert promote.promote(run_id, tmp_path / "models")
    metadata = json.loads((tmp_path / "models" / "metadata.json").read_text())
    assert metadata["version"] == "1"


def test_weak_model_is_rejected(temporary_mlflow, tmp_path, monkeypatch):
    monkeypatch.setattr(promote, "MINIMUM_METRICS", {"roc_auc": 0.999})
    run_id = train(temporary_mlflow)
    assert not promote.promote(run_id, tmp_path / "models")
    assert not (tmp_path / "models" / "model.joblib").exists()
