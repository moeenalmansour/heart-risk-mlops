$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)

if (-not (Test-Path .venv)) {
    python -m venv .venv
    .\.venv\Scripts\pip install -r requirements-train.txt
}

$env:MLFLOW_TRACKING_URI = "sqlite:///mlflow.db"
.\.venv\Scripts\python -m training.train
.\.venv\Scripts\python -m training.promote
if ($LASTEXITCODE -ne 0) { throw "Promotion gate failed" }

minikube status *> $null
if ($LASTEXITCODE -ne 0) { minikube start --driver=docker }

docker build -t heart-risk-api:local .
minikube image load heart-risk-api:local

kubectl apply -k k8s/
kubectl -n heart-risk set image deployment/heart-risk-api api=heart-risk-api:local
kubectl -n heart-risk rollout status deployment/heart-risk-api --timeout=300s
kubectl -n heart-risk get pods,svc

Write-Host "Open the API: kubectl -n heart-risk port-forward svc/heart-risk-api 8000:80"
Write-Host "Then visit:   http://localhost:8000/docs"
