# Team & ownership

Each member owns one component: they open the PR for it, and another member reviews it.

| # | Member | Student ID | Component | Files | Reviewer |
|---|---|---|---|---|---|
| 1 | Ahmad Ghandi Al-Qawaqneh | 172934 | **ML training + MLflow promotion gate** | `training/`, `app/features.py`, `tests/test_training.py`, `tests/test_promote.py`, `pyproject.toml` | #2 |
| 2 | Mutaz Mohammad Malkawi | 177602 | **API + tests** | `app/main.py`, `app/schemas.py`, `app/predictor.py`, `tests/conftest.py`, `tests/test_api.py` | #3 |
| 3 | Mahmoud Rami Al-Safadi | 181671 | **Docker + CI** | `Dockerfile`, `.dockerignore`, `.github/workflows/ci.yml`, `scripts/smoke_test.py` | #4 |
| 4 | Hashem Murad Khalifeh Bani Issa | 183129 | **Kubernetes + GitOps (Argo CD)** | `k8s/`, `argocd/`, `scripts/*.ps1` | #5 |
| 5 | Mohammad Moeen Qaseem Almansour | 162464 | **Docs: runbook, architecture, cost** | `docs/RUNBOOK.md`, `docs/architecture.md`, `COST.md` | #1 |

## Merge order (each PR builds on the previous one)

1. `main`: base scaffold (README, requirements, .gitignore, data, this file)
2. `feat/training-gate`: training + MLflow + promotion gate (+ `features.py`)
3. `feat/api`: FastAPI service + API tests
4. `feat/docker-ci`: Dockerfile + CI → **green CI on main**
5. `feat/k8s-gitops`: Kubernetes manifests + Argo CD + deploy scripts
6. `docs/runbook-cost`: runbook, architecture diagram, cost analysis

## Video prep: what each owner should be able to explain

**Training + gate:** How is the data split into train and test? What does the pipeline do (fill missing values, scale, Logistic Regression)? What is saved in MLflow (parameter, metrics, model)? Which three scores does the gate check and why is recall important here? What does the `champion` alias mean? Why does `features.py` exist (same column order in training and in the API)?

**API + tests:** What does each endpoint do? What is the difference between `/health` and `/ready`? How does Pydantic reject bad input (422)? Why is the model loaded once at startup (lifespan) and not on every request? How do the tests get a model (fixture in `conftest.py`)?

**Docker + CI:** Why two stages in the Dockerfile? Why copy `requirements.txt` before the code (layer cache)? Why run as a non-root user? Walk through the 3 CI jobs. Why does the gate run before the image is built? What does Trivy check?

**Kubernetes + GitOps:** What do the Deployment, Service, Namespace and kustomization files do? What do the liveness and readiness probes do? Why 2 replicas? What is GitOps, and why does CI change a file in Git instead of running `kubectl apply`? What do `prune` and `selfHeal` mean in Argo CD?

**Docs:** What are the SLOs? Walk through the architecture diagram. What do you do for `CrashLoopBackOff`, `0/1` ready and `ImagePullBackOff`? How do you roll back? How was the cloud cost calculated?
