# AI Cost Watch

Tracks what AI (LLM) token usage costs and flags when a budget is crossed.
Prices in `app.py` are made-up examples.

Stack: Python, Docker, Kubernetes (kind), shell, GitHub Actions.

## Run (Linux, with Docker, kind and kubectl installed)
    export API_KEY=$(openssl rand -hex 16)
    ./deploy.sh
    kubectl --context kind-dev port-forward svc/cost-watch 8080:80

In a second terminal (export the same API_KEY):

    curl -X POST localhost:8080/usage -H "X-API-Key: $API_KEY" \
      -d '{"model":"large","input_tokens":2000000,"output_tokens":500000}'
    curl localhost:8080/metrics

The sample costs 13.5 USD, so `ai_budget_exceeded` becomes 1.

## Remove
    kind delete cluster --name dev

## Limitations
Totals reset when the pod restarts. Only one replica. No TLS. Reading /metrics needs no key.
