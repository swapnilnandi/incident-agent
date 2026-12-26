"""Simulated live data platform: a GET-only HTTP API, plus the agent's read-only client."""
import json, re, threading, urllib.request, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

KINDS = ("signal", "lineage", "logs", "changes", "metrics", "history")
MASKS = [(r"(?i)bearer\s+[\w.~+/=-]{8,}", "Bearer ***"), (r"eyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]+", "***"), (r"AKIA[0-9A-Z]{16}", "***"),
         (r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----", "***"), (r"\+\d{1,3}[\s-]?\d{10}", "***"),
         (r"(?i)(password|passwd|secret|token|api[_-]?key)(\s*[=:]\s*)[^\s,;\"']+", r"\1\2***"),
         (r"[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{1,63}", "***@***"),
         (r"AIza[0-9A-Za-z_-]{20,}|sk-[0-9A-Za-z_-]{16,}", "***"),
         (r"\b\d{10,16}\b", "***")]

def mask(x):
    if isinstance(x, str):
        if len(x) > 20000:   # bound work per field; a huge line cannot stall the agent
            x = x[:20000] + " ...[truncated]"
        for pattern, repl in MASKS:
            x = re.sub(pattern, repl, x)
        return x
    if isinstance(x, list):
        return [mask(v) for v in x]
    if isinstance(x, dict):
        return {k: "***" if re.fullmatch(r"(?i)password|secret|token|api_?key", k) else mask(v) for k, v in x.items()}
    return x

def serve(incidents):
    """Serve incidents on a free local port. Only GET exists, so writes get HTTP 501."""
    from normalize import normalize
    incidents = {k: normalize(v) for k, v in incidents.items()}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urllib.parse.urlparse(self.path)
            parts = url.path.strip("/").split("/")
            if len(parts) != 2 or parts[0] not in incidents or parts[1] not in KINDS:
                return self.send_error(404)
            data = incidents[parts[0]].get(parts[1], [])
            comp = urllib.parse.parse_qs(url.query).get("component", [None])[0]
            if comp and isinstance(data, list):
                data = [r for r in data if r.get("component") == comp]
            body = json.dumps(data).encode()
            self.send_response(200)
            self.end_headers()
            self.wfile.write(body)
        def log_message(self, *args):
            pass
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}"

class Client:
    """Read-only client. Masks data, records evidence IDs and traces every call."""
    def __init__(self, base, incident):
        self.base, self.incident = base, incident
        self.evidence, self.trace = {}, []

    def get(self, kind, component=None):
        if kind not in KINDS:
            raise ValueError("unknown read tool: " + kind)
        url = f"{self.base}/{self.incident}/{kind}"
        if component:
            url += "?" + urllib.parse.urlencode({"component": component})
        with urllib.request.urlopen(url, timeout=10) as r:
            data = mask(json.load(r))
        if isinstance(data, list):
            for rec in data:
                self.evidence[rec["id"]] = rec
        self.trace.append({"step": len(self.trace) + 1, "tool": kind, "component": component,
                           "returned": [r["id"] for r in data] if isinstance(data, list) else "object"})
        return data
