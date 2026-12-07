# Heart Disease Risk: ML Service

![CI](https://github.com/moeenalmansour/heart-risk-mlops/actions/workflows/ci.yml/badge.svg)

A FastAPI service that predicts the risk of heart disease from 13 medical measurements.
It is trained with MLflow, checked by a promotion gate, packed in Docker, tested and scanned by CI,
and deployed to minikube with Argo CD (GitOps).

AI381 Machine Learning Operations, Project Part 1. Team: [docs/TEAM.md](docs/TEAM.md)

| Document | Link |
|---|---|
| Architecture diagram | [docs/architecture.md](docs/architecture.md) |
| Runbook | [docs/RUNBOOK.md](docs/RUNBOOK.md) |
| Cost | [COST.md](COST.md) |

## Problem, data and SLO

- **Problem:** find patients with a high risk of heart disease so a doctor can check them.
- **Data:** [UCI Heart Disease (Cleveland)](https://archive.ics.uci.edu/dataset/45/heart+disease), 303 patients.
  Original file: [processed.cleveland.data](https://archive.ics.uci.edu/ml/machine-learning-databases/heart-disease/processed.cleveland.data).
  Our cleaned copy is `data/heart.csv`: readable column names, `?` turned into empty values,
  and the target `has_disease` is 1 if the original value is above 0, otherwise 0.
- **Model:** Logistic Regression (scikit-learn).
- **SLO:** 99.5% of requests succeed and 95% of requests answer in under 200 ms.

## Project structure

```
app/          the API (main.py, schemas.py, predictor.py, features.py)
training/     train.py (train + log to MLflow), promote.py (promotion gate)
tests/        19 tests
data/         heart.csv
k8s/          Kubernetes files (namespace, deployment, service, kustomization)
argocd/       Argo CD application (GitOps)
scripts/      smoke test and minikube scripts
Dockerfile    container image
.github/      CI pipeline
```

## Run on your computer

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt

pytest
ruff check .

$env:MLFLOW_TRACKING_URI = "sqlite:///mlflow.db"
python -m training.train
python -m training.promote
mlflow ui --backend-store-uri sqlite:///mlflow.db

uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs to try the API.

## API

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | The app is running |
| GET | `/ready` | The model is loaded and the app can take requests |
| GET | `/model-info` | Model version and its test scores |
| POST | `/predict` | Takes one patient and returns the risk |

Example request body for `/predict`:

```json
{
  "age": 63, "sex": 1, "chest_pain_type": 1, "resting_blood_pressure": 145,
  "cholesterol": 233, "fasting_blood_sugar": 1, "resting_ecg": 2, "max_heart_rate": 150,
  "exercise_angina": 0, "st_depression": 2.3, "st_slope": 3, "major_vessels": 0, "thalassemia": 6
}
```

## Promotion gate

`training/promote.py` only accepts a model if it reaches all of these scores on the test data:

| Metric | Minimum |
|---|---|
| ROC-AUC | 0.85 |
| F1 | 0.75 |
| Recall | 0.75 |

If the model passes, it gets the MLflow alias `champion` and is saved to `models/` for the Docker image.
If it fails, CI stops and no image is built.

## CI pipeline (.github/workflows/ci.yml)

1. **test:** lint with ruff, run the tests with pytest
2. **build:** train, run the promotion gate, build the Docker image, scan it with Trivy, push it to GHCR
3. **deploy:** write the new image tag into `k8s/kustomization.yaml` and commit it, so Argo CD deploys it

## Docker
Make sure to train and promote the model first (`python -m training.train` and `python -m training.promote`) so `models/` is populated before building the image:
```powershell
docker build -t heart-risk-api .
docker run -p 8000:8000 heart-risk-api
python scripts/smoke_test.py http://localhost:8000
```

## Deploy to minikube

First run, once: `.\scripts\set-owner.ps1 -Username <your-github-username>`

| Way | Command |
|---|---|
| GitOps with Argo CD | `.\scripts\bootstrap-minikube.ps1` |
| Offline (no GitHub needed) | `.\scripts\deploy-local-minikube.ps1` |

Then: `kubectl -n heart-risk port-forward svc/heart-risk-api 8000:80` and open http://localhost:8000/docs

For the GitOps way, the image on GHCR must be public:
GitHub profile → Packages → heart-risk-mlops → Package settings → Change visibility → Public.
