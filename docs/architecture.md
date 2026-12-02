# Architecture

```mermaid
flowchart LR
    dev([Developer]) -- push --> repo[(GitHub repo)]

    subgraph CI[GitHub Actions]
        test[Lint + tests] --> train[Train model<br/>log to MLflow]
        train --> gate{Promotion gate}
        gate -- fail --> stop([Stop])
        gate -- pass --> build[Build Docker image]
        build --> scan[Trivy scan]
        scan --> push[Push to GHCR]
        push --> bump[Update image tag<br/>in k8s/]
    end

    repo --> CI
    push --> ghcr[(GHCR)]
    bump --> repo

    subgraph minikube
        argo[Argo CD] --> deploy[Deployment<br/>2 pods]
        deploy --> service[Service<br/>port 30080]
    end

    repo -- watches k8s/ --> argo
    ghcr -- pull image --> deploy
    user([User]) -- POST /predict --> service
```

## Parts

| Part | Files | Job |
|---|---|---|
| API | `app/` | Checks the input and returns the prediction |
| Training | `training/train.py` | Trains the model and logs it to MLflow |
| Promotion gate | `training/promote.py` | Accepts the model only if its scores are good enough |
| Docker | `Dockerfile` | Packs the API and the model into one image |
| CI | `.github/workflows/ci.yml` | Tests, trains, builds, scans, pushes and updates the tag |
| Kubernetes | `k8s/` | Runs 2 copies of the API on minikube |
| GitOps | `argocd/application.yaml` | Argo CD keeps minikube the same as the `k8s/` folder in Git |

## Main decisions

1. **The model is inside the image.** One image tag = one exact code + model. To roll back, use the old tag.
2. **The gate runs before the build.** A bad model never becomes an image.
3. **Two health checks.** `/health` says the app is alive. `/ready` says the model is loaded.
   Kubernetes only sends traffic to pods that are ready.
4. **Git decides what runs.** CI never touches the cluster. It changes a file in Git and Argo CD applies it.
