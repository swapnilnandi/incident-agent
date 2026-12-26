"""Accept incident data in other shapes (cloud-log style fields, git commits, edge lists) and convert it to the canonical form."""
import re

TIME = ("time", "timestamp", "ts", "@timestamp", "eventTime", "created_at", "date", "authored_date")
COMP = ("component", "service", "resource.labels.service_name", "resource.labels.job_name", "resource.labels.module_id",
        "job", "task_id", "dag_id", "source", "app", "pipeline", "table", "repo")
TEXT = ("message", "msg", "text", "textPayload", "jsonPayload.message", "protoPayload.status.message", "description", "summary", "title", "subject")
LEVEL = ("level", "severity", "levelname", "log_level")
CHANGE_WORDS = [  # first match wins; used only when a change record has no type
    ("iam", r"\b(iam|role|permission|credential|service account|rbac|acl)\b"),
    ("schema", r"\b(schema|column|migration|contract|field)\b"),
    ("sql", r"\b(sql|query|dbt|view|stored procedure|join)\b"),
    ("cloud_config", r"\b(quota|region|bigquery|gcs|pubsub|dataflow|bucket)\b"),
    ("dependency", r"\b(rate|polling|interval|retry|timeout|api key|client library|upgrade|bump)\b"),
    ("pipeline", r"\b(dag|schedule|cron|trigger|orchestrat|airflow)\b"),
    ("infra", r"\b(node|cluster|autoscal|vm|disk|network|firewall)\b"),
    ("config", r"\b(config|memory|cpu|limit|env var|setting|flag)\b"),
    ("source_data", r"\b(vendor|source file|upstream feed|export format)\b"),
    ("code", r"\b(fix|refactor|deploy|release|commit|merge|revert|bug|feature)\b"),
]

def pick(d, keys, default=None):
    for k in keys:
        cur = d
        for part in k.split("."):
            cur = cur.get(part) if isinstance(cur, dict) else None
        if cur not in (None, ""):
            return cur
    return default

def infer_change_type(text):
    for kind, pattern in CHANGE_WORDS:
        if re.search(pattern, str(text), re.I):
            return kind
    return "code"

def _ids(rows, prefix):
    for i, r in enumerate(rows, 1):
        r.setdefault("id", f"{prefix}-{i}")
    return rows

def normalize(inc):
    out = dict(inc)
    sig = inc.get("signal", {})
    out["signal"] = {"component": pick(sig, COMP), "time": str(pick(sig, TIME)), "description": str(pick(sig, TEXT, "Alert"))}
    logs = [{"component": pick(r, COMP), "level": pick(r, LEVEL, "INFO"), "time": str(pick(r, TIME)), "message": str(pick(r, TEXT, ""))}
            | ({"id": r["id"]} if "id" in r else {}) for r in inc.get("logs", [])]
    changes = []
    for r in inc.get("changes", []):
        text = pick(r, TEXT, "")
        changes.append({"component": pick(r, COMP), "type": r.get("type") or r.get("kind") or r.get("category") or infer_change_type(text),
                        "time": str(pick(r, TIME)), "summary": str(text)} | ({"id": r["id"]} if "id" in r else {}))
    metrics = [{"component": pick(r, COMP), "name": pick(r, ("name", "metric"), "metric"), "value": r.get("value"),
                "baseline": pick(r, ("baseline", "expected", "normal")), "time": str(pick(r, TIME))}
               | ({"id": r["id"]} if "id" in r else {}) for r in inc.get("metrics", []) if r.get("value") is not None]
    out["logs"], out["changes"], out["metrics"] = _ids(logs, "LOG"), _ids(changes, "CHG"), _ids(metrics, "MET")
    out["history"] = [h | {"id": h.get("id", f"HIS-{i}")} for i, h in enumerate(inc.get("history", []), 1)]
    lin = inc.get("lineage") or {}
    if "edges" in lin:     # edge list: [from, to] means "from" feeds "to"
        graph = {}
        for a, b in lin["edges"]:
            graph.setdefault(a, {"upstream": []}); graph.setdefault(b, {"upstream": []})
            graph[b]["upstream"].append(a)
        for node, info in (lin.get("criticality") or {}).items():
            graph.setdefault(node, {"upstream": []})["criticality"] = info
        lin = graph
    out["lineage"] = lin
    return out
