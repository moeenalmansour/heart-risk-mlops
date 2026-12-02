$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)

minikube start --driver=docker

kubectl create namespace argocd --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -n argocd --server-side -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl -n argocd rollout status deployment/argocd-server --timeout=300s

kubectl apply -f argocd/application.yaml

$secret = kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}"
$password = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($secret))
Write-Host "Argo CD UI: kubectl -n argocd port-forward svc/argocd-server 8080:443"
Write-Host "Then visit: https://localhost:8080  (user: admin, password: $password)"
Write-Host "API:        kubectl -n heart-risk port-forward svc/heart-risk-api 8000:80"
