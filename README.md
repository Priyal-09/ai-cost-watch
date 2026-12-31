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

## Screenshots
### Pod running
![Pod running]
<img width="1068" height="187" alt="image" src="https://github.com/user-attachments/assets/49c4c433-ff17-462d-a143-acd440063aa7" />
### Budget alert
![Budget alert]
<img width="1203" height="228" alt="image" src="https://github.com/user-attachments/assets/6866442e-0ba1-47db-9c88-8d0a93f18914" />
### GitHub Actions run
![Successful run]
<img width="980" height="122" alt="image" src="https://github.com/user-attachments/assets/5995eaf2-6aa4-4e06-a131-b38f66d4e640" />

## Remove
    kind delete cluster --name dev

## Limitations
Totals reset when the pod restarts. Only one replica. No TLS. Reading /metrics needs no key.

