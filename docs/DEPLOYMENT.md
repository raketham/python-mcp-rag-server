# Deployment Guide

## Local

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
rag-ingest sample.md
python-mcp-rag-server
```

The MCP endpoint is:

```text
http://localhost:8000/mcp
```

## Docker

```bash
docker compose up --build
```

Document and vector-store directories are mounted as local volumes.

## EKS

1. Build the Docker image.
2. Push it to Amazon ECR.
3. Replace `REPLACE_WITH_IMAGE` in `deploy/k8s/deployment.yaml`.
4. Apply the manifests:

```bash
kubectl apply -f deploy/k8s/namespace.yaml
kubectl apply -f deploy/k8s/pvc.yaml
kubectl apply -f deploy/k8s/deployment.yaml
kubectl apply -f deploy/k8s/service.yaml
```

5. Put an authenticated HTTPS ingress/API gateway in front of the service.
6. Provide secrets through Secrets Manager / External Secrets / your approved mechanism.
7. For shared multi-replica RAG, use a shared vector database rather than the included local NumPy store.
