from app.features import FEATURE_NAMES
from training.promote import failed_checks
from training.train import build_model, evaluate, load_data

DATA_PATH = "data/heart.csv"


def test_load_data_returns_all_rows_and_features():
    features, labels = load_data(DATA_PATH)
    assert features.shape == (303, len(FEATURE_NAMES))
    assert set(labels) == {0, 1}


def test_model_is_better_than_guessing():
    features, labels = load_data(DATA_PATH)
    model = build_model().fit(features, labels)
    assert evaluate(model, features, labels)["roc_auc"] > 0.75


def test_gate_passes_good_metrics():
    assert failed_checks({"roc_auc": 0.9, "f1": 0.8, "recall": 0.8}) == []


def test_gate_fails_low_metric():
    assert failed_checks({"roc_auc": 0.9, "f1": 0.6, "recall": 0.8}) == ["f1"]


def test_gate_fails_missing_metric():
    assert failed_checks({"roc_auc": 0.9}) == ["f1", "recall"]
