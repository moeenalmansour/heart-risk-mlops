# Cost

## What we pay now

| Item | Cost |
|---|---|
| minikube on a laptop | $0 |
| GitHub Actions (free for public repos, 2,000 free minutes for private) | $0 |
| GHCR image storage (free for public images) | $0 |
| MLflow with a local SQLite file | $0 |
| **Total** | **$0 per month** |

## If it ran in the cloud (estimate)

We assume 2 pods running all month (730 hours), each using 0.1 CPU and 192 MB of memory.
Prices are rough averages for managed Kubernetes and can change.

| Item | Calculation | About $ per month |
|---|---|---|
| CPU | 2 pods × 0.1 CPU × 730 h × $0.045 | 6.6 |
| Memory | 2 pods × 0.19 GB × 730 h × $0.005 | 1.4 |
| Load balancer | 1 × $18 | 18 |
| Kubernetes cluster fee | $0 (free tier) to $73 | 0 – 73 |
| MLflow server (small VM + database) | | 15 – 25 |
| **Total** | | **about $40 – 125** |

## How we kept the cost low

- **Small CPU request (0.1 CPU).** Logistic Regression answers in under 1 ms, so it needs very little CPU.
- **Only 2 pods.** That is the minimum to keep the app up while one pod restarts or updates.
- **Slim base image.** The image is about 585 MB, so it downloads and starts faster.
- **Model inside the image.** No extra storage service is needed to load the model.

## What would make it more expensive

- A bigger model (for example a neural network) needs more CPU, memory or even a GPU.
- More traffic needs more pods.
- Higher availability (99.9%) needs pods in more than one zone, about double the cost.
