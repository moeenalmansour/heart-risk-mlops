from pathlib import Path

import mlflow
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from app.features import FEATURE_NAMES, TARGET_NAME

DATA_PATH = "data/heart.csv"
MODEL_NAME = "heart-risk"
RANDOM_SEED = 42


def load_data(path: str):
    data = pd.read_csv(path)
    return data[FEATURE_NAMES].to_numpy(), data[TARGET_NAME].to_numpy()


def build_model():
    return make_pipeline(
        SimpleImputer(strategy="median"),
        StandardScaler(),
        LogisticRegression(max_iter=1000),
    )


def evaluate(model, features, labels) -> dict:
    predictions = model.predict(features)
    probabilities = model.predict_proba(features)[:, 1]
    return {
        "accuracy": accuracy_score(labels, predictions),
        "recall": recall_score(labels, predictions),
        "f1": f1_score(labels, predictions),
        "roc_auc": roc_auc_score(labels, probabilities),
    }


def train(data_path: str = DATA_PATH) -> str:
    features, labels = load_data(data_path)
    train_x, test_x, train_y, test_y = train_test_split(
        features, labels, test_size=0.2, stratify=labels, random_state=RANDOM_SEED
    )
    model = build_model()
    model.fit(train_x, train_y)
    metrics = evaluate(model, test_x, test_y)

    mlflow.set_experiment(MODEL_NAME)
    with mlflow.start_run() as run:
        mlflow.log_param("model_type", "logistic_regression")
        mlflow.log_metrics(metrics)
        mlflow.sklearn.log_model(model, "model", registered_model_name=MODEL_NAME)
    print(f"Run {run.info.run_id}: {metrics}")
    return run.info.run_id


if __name__ == "__main__":
    Path("last_run_id.txt").write_text(train())
