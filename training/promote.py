import json
import sys
from pathlib import Path

import joblib
import mlflow
from mlflow import MlflowClient

from training.train import MODEL_NAME

MINIMUM_METRICS = {"roc_auc": 0.85, "f1": 0.75, "recall": 0.75}
OUTPUT_DIR = Path("models")


def failed_checks(metrics: dict) -> list[str]:
    return [name for name, minimum in MINIMUM_METRICS.items() if metrics.get(name, 0) < minimum]


def export_model(run_id: str, version: str, metrics: dict, output_dir: Path):
    output_dir.mkdir(exist_ok=True)
    model = mlflow.sklearn.load_model(f"runs:/{run_id}/model")
    joblib.dump(model, output_dir / "model.joblib")
    metadata = {"version": version, "metrics": metrics}
    (output_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))


def promote(run_id: str, output_dir: Path = OUTPUT_DIR) -> bool:
    client = MlflowClient()
    metrics = client.get_run(run_id).data.metrics
    failures = failed_checks(metrics)
    if failures:
        print(f"Gate FAILED, below minimum: {failures}")
        return False

    version = client.search_model_versions(f"run_id='{run_id}'")[0].version
    client.set_registered_model_alias(MODEL_NAME, "champion", version)
    export_model(run_id, str(version), metrics, output_dir)
    print(f"Gate PASSED, model version {version} promoted")
    return True


if __name__ == "__main__":
    run_id = Path("last_run_id.txt").read_text().strip()
    sys.exit(0 if promote(run_id) else 1)
