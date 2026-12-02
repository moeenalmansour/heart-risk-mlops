import json

import joblib
import pytest
from fastapi.testclient import TestClient

from training.train import build_model, load_data

DATA_PATH = "data/heart.csv"


@pytest.fixture(scope="session")
def model_dir(tmp_path_factory):
    folder = tmp_path_factory.mktemp("model")
    features, labels = load_data(DATA_PATH)
    joblib.dump(build_model().fit(features, labels), folder / "model.joblib")
    metadata = {"version": "test", "metrics": {"roc_auc": 0.9}}
    (folder / "metadata.json").write_text(json.dumps(metadata))
    return folder


@pytest.fixture
def client(model_dir, monkeypatch):
    monkeypatch.setenv("MODEL_PATH", str(model_dir / "model.joblib"))
    monkeypatch.setenv("METADATA_PATH", str(model_dir / "metadata.json"))
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def client_without_model(tmp_path, monkeypatch):
    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "missing.joblib"))
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def patient():
    return {
        "age": 63,
        "sex": 1,
        "chest_pain_type": 1,
        "resting_blood_pressure": 145,
        "cholesterol": 233,
        "fasting_blood_sugar": 1,
        "resting_ecg": 2,
        "max_heart_rate": 150,
        "exercise_angina": 0,
        "st_depression": 2.3,
        "st_slope": 3,
        "major_vessels": 0,
        "thalassemia": 6,
    }
