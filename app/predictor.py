import json
from pathlib import Path

import joblib

from app.features import FEATURE_NAMES

HIGH_RISK_THRESHOLD = 0.5


class Predictor:
    def __init__(self, model, version: str, metrics: dict):
        self.model = model
        self.version = version
        self.metrics = metrics

    def risk_probability(self, patient: dict) -> float:
        row = [[patient[name] for name in FEATURE_NAMES]]
        return float(self.model.predict_proba(row)[0][1])


def load_predictor(model_path: str, metadata_path: str) -> Predictor | None:
    if not Path(model_path).exists():
        return None
    model = joblib.load(model_path)
    metadata = json.loads(Path(metadata_path).read_text())
    return Predictor(model, metadata["version"], metadata["metrics"])
