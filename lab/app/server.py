"""homelab-status: checks a list of TCP or HTTP targets and reports the result.

Standard library only. Endpoints: / (summary), /healthz (process alive), /readyz (config loaded),
/metrics (Prometheus text format). Targets come from a JSON file, so Kubernetes supplies them as a ConfigMap.
"""
import json
import os
import socket
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CONFIG = os.environ.get("STATUS_CONFIG", "/config/targets.json")


def load(path=CONFIG):
    with open(path) as f:
        targets = json.load(f)["targets"]
    for t in targets:
        if not {"name", "type", "address"} <= t.keys() or t["type"] not in ("tcp", "http"):
            raise ValueError(f"bad target: {t}")
    return targets


def check(target, timeout=2.0):
    """Return (ok, seconds, detail). Never raises: a failed check is a result, not a crash."""
    start = time.monotonic()
    try:
        if target["type"] == "tcp":
            host, port = target["address"].rsplit(":", 1)
            socket.create_connection((host, int(port)), timeout).close()
            detail = "connected"
        else:
            with urllib.request.urlopen(target["address"], timeout=timeout) as r:
                detail = f"HTTP {r.status}"
        ok = True
    except (OSError, ValueError) as e:
        ok, detail = False, f"{type(e).__name__}: {e}"
    return ok, time.monotonic() - start, detail


def metrics(results):
    out = ["# TYPE homelab_target_up gauge", "# TYPE homelab_target_seconds gauge"]
    for name, (ok, secs, _) in results.items():
        label = name.replace("\\", "\\\\").replace('"', '\\"')
        out += [f'homelab_target_up{{target="{label}"}} {int(ok)}',
                f'homelab_target_seconds{{target="{label}"}} {secs:.4f}']
    return "\n".join(out) + "\n"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/healthz":
            return self.reply(200, "ok\n")
        try:
            targets = load()
        except (OSError, ValueError, KeyError) as e:
            return self.reply(503, f"config not usable: {e}\n")
        if self.path == "/readyz":
            return self.reply(200, "ready\n")
        if self.path not in ("/", "/metrics"):
            return self.reply(404, "not found\n")
        results = {t["name"]: check(t) for t in targets}
        if self.path == "/metrics":
            return self.reply(200, metrics(results), "text/plain; version=0.0.4")
        body = {n: {"up": ok, "seconds": round(s, 4), "detail": d} for n, (ok, s, d) in results.items()}
        return self.reply(200, json.dumps(body, indent=2) + "\n", "application/json")

    def reply(self, code, body, kind="text/plain"):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        if self.path not in ("/healthz", "/readyz"):  # probe noise hides real requests
            print(f"{self.address_string()} {fmt % args}", flush=True)


if __name__ == "__main__":
    addr = (os.environ.get("BIND", "0.0.0.0"), int(os.environ.get("PORT", "8000")))
    print(f"listening on {addr[0]}:{addr[1]}", flush=True)
    ThreadingHTTPServer(addr, Handler).serve_forever()
