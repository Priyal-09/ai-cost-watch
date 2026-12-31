#!/usr/bin/env bash
# Build the image and deploy to a local kind cluster.
set -euo pipefail
cd "$(dirname "$0")"
: "${API_KEY:?Set API_KEY first}"
CTX=kind-dev

kind get clusters | grep -qx dev || kind create cluster --name dev
docker build -t cost-watch:1.0 .
kind load docker-image cost-watch:1.0 --name dev
kubectl --context "$CTX" create secret generic cost-watch \
  --from-literal=api-key="$API_KEY" --dry-run=client -o yaml | kubectl --context "$CTX" apply -f -
kubectl --context "$CTX" apply -f k8s/app.yaml
kubectl --context "$CTX" rollout restart deployment/cost-watch
kubectl --context "$CTX" rollout status deployment/cost-watch --timeout=120s
