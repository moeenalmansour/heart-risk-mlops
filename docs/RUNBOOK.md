# Runbook

What to do when something goes wrong with the heart-risk API.
Namespace: `heart-risk`.

## SLO

| What | Target |
|---|---|
| Availability | 99.5% of requests succeed (about 3.6 hours of downtime allowed per month) |
| Speed | 95% of requests answer in under 200 ms |

## Check that everything is fine

```powershell
kubectl -n heart-risk get pods
kubectl -n heart-risk port-forward svc/heart-risk-api 8000:80
python scripts/smoke_test.py http://localhost:8000
```

All pods should show `1/1 Running`.

## Problems and fixes

### Pod shows `CrashLoopBackOff`
The app keeps crashing.
1. Read the error: `kubectl -n heart-risk logs <pod-name> --previous`
2. If it says `OOMKilled`, raise the memory limit in `k8s/deployment.yaml`.
3. If a new version caused it, roll back (see below).

### Pod shows `0/1` (Running but not ready)
The model did not load, so `/ready` fails.
1. Check that the "Promotion gate" step passed in CI for that version.
2. Roll back to the last version that worked.

### Pod shows `ImagePullBackOff`
Kubernetes cannot download the image.
1. Make the GHCR package public (GitHub → Packages → heart-risk-mlops → Package settings).
2. Check that the tag in `k8s/kustomization.yaml` exists on GHCR.

### Many `422` errors
The client sent wrong data (missing field or value out of range). Not a server problem.
Show them the schema at `/docs`.

### Argo CD shows `OutOfSync`
Someone changed the cluster by hand. Argo CD will put it back to what Git says.
Make changes in Git, not with `kubectl edit`.

## Roll back

Undo the last deploy commit. Argo CD will deploy the old version:

```powershell
git log --oneline -- k8s/kustomization.yaml
git revert <commit-id>
git push
```

Emergency only (Argo CD will undo it later): `kubectl -n heart-risk rollout undo deployment/heart-risk-api`

## Release a new model

1. Change the training code in a pull request.
2. CI trains the model and runs the promotion gate.
3. If the gate fails, the CI log shows which score was too low.
4. After merging to `main`, CI pushes the image and updates the tag, and Argo CD deploys it.

## Useful commands

| Task | Command |
|---|---|
| See logs | `kubectl -n heart-risk logs -l app=heart-risk-api` |
| Restart pods | `kubectl -n heart-risk rollout restart deployment/heart-risk-api` |
| Argo CD UI | `kubectl -n argocd port-forward svc/argocd-server 8080:443` |
| MLflow UI | `mlflow ui --backend-store-uri sqlite:///mlflow.db` |
