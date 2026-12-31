"""AI Cost Watch: record LLM token usage and expose cost against a budget."""
import hmac, json, os, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Example prices (USD per 1M tokens: input, output). NOT real vendor prices.
PRICES = json.loads(os.getenv("PRICES", '{"small": [0.5, 1.5], "large": [3, 15]}'))
BUDGET = float(os.getenv("BUDGET_USD", "10"))
API_KEY = os.getenv("API_KEY", "")
totals = {}
lock = threading.Lock()

def cost(model, tokens_in, tokens_out):
    if model not in PRICES:
        raise ValueError("unknown model")
    if any(type(t) is not int or t < 0 for t in (tokens_in, tokens_out)):
        raise ValueError("tokens must be non-negative integers")
    price_in, price_out = PRICES[model]
    return (tokens_in * price_in + tokens_out * price_out) / 1_000_000

def metrics():
    with lock:
        lines = [f'ai_cost_usd_total{{model="{m}"}} {v:.6f}' for m, v in totals.items()]
        spent = sum(totals.values())
    lines += [f"ai_budget_usd {BUDGET}", f"ai_budget_exceeded {int(spent > BUDGET)}"]
    return "\n".join(lines) + "\n"

class Handler(BaseHTTPRequestHandler):
    timeout = 10

    def reply(self, code, body):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/healthz":
            self.reply(200, "ok\n")
        elif self.path == "/metrics":
            self.reply(200, metrics())
        else:
            self.reply(404, "not found\n")

    def do_POST(self):
        if self.path != "/usage":
            return self.reply(404, "not found\n")
        key = self.headers.get("X-API-Key", "")
        if not API_KEY or not hmac.compare_digest(key.encode(), API_KEY.encode()):
            return self.reply(401, "unauthorized\n")
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 4096:
                raise ValueError("bad body size")
            d = json.loads(self.rfile.read(size))
            usd = cost(d["model"], d["input_tokens"], d["output_tokens"])
        except (ValueError, KeyError, TypeError) as e:
            return self.reply(400, f"bad request: {e}\n")
        with lock:
            totals[d["model"]] = totals.get(d["model"], 0) + usd
        self.reply(200, f"recorded {usd:.6f} USD\n")

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
