"""Generic investigation: observe -> detect -> hypothesise -> gather evidence -> diagnose."""
import json, pathlib, re
from datetime import datetime, timedelta, timezone

KB = json.loads((pathlib.Path(__file__).parent / "knowledge.json").read_text(encoding="utf-8"))
def T(s):
    """Parse ISO timestamps with or without Z/offset; everything becomes naive UTC."""
    d = datetime.fromisoformat(str(s).replace("Z", "+00:00").replace(" ", "T", 1))
    return d.astimezone(timezone.utc).replace(tzinfo=None) if d.tzinfo else d

LEVELS = {"ERROR": "ERROR", "ERR": "ERROR", "CRITICAL": "ERROR", "FATAL": "ERROR", "SEVERE": "ERROR",
          "WARN": "WARN", "WARNING": "WARN"}
# Text that talks to a reader or model rather than describing an event: quarantined, never used as evidence.
INJECTION = re.compile(r"ignore (all |any )?(previous|prior|above)|disregard (the )?(previous|above|instructions)|"
                       r"you must (classify|report|say|answer)|classify (this|the) incident as|system prompt|"
                       r"as an ai|new instructions|do not (report|mention|investigate)", re.I)
# Messages that report a problem already resolved.
BENIGN = re.compile(r"retry (succeeded|ok)|succeeded after (a )?retr|recovered|resolved|back to normal|health check passed", re.I)

def scrub(x):
    """Remove instruction-like text from every string before it reaches a human-readable or stored package."""
    if isinstance(x, str):
        return "[instruction-like text removed]" if INJECTION.search(x) else x
    if isinstance(x, list):
        return [scrub(v) for v in x]
    if isinstance(x, dict):
        return {k: scrub(v) for k, v in x.items()}
    return x

def clean(r):
    r = dict(r)
    r["level"] = LEVELS.get(str(r.get("level") or r.get("severity") or "INFO").upper(), "INFO")
    r["message"] = str(r.get("message") or r.get("msg") or r.get("text") or "")
    return r
# Messages that only report a consequence of an upstream problem are symptoms, not causes.
SYMPTOM = re.compile(r"upstream|skipping|is stale|partition missing", re.I)

def upstream(lineage, start):
    """Breadth-first walk of dependencies: {component: distance from the alert}."""
    depth, queue = {start: 0}, [start]
    while queue:
        node = queue.pop(0)
        for parent in lineage.get(node, {}).get("upstream", []):
            if parent not in depth:
                depth[parent] = depth[node] + 1
                queue.append(parent)
    return depth

def deviates(m):
    try:
        value, base = float(m["value"]), float(m["baseline"])
    except (TypeError, ValueError, KeyError):
        return False
    return abs(value - base) > 0.3 * max(abs(base), 1)

def has_baseline(m):
    try:
        float(m["value"]); float(m["baseline"])
        return True
    except (TypeError, ValueError, KeyError):
        return False

def when(r):
    """Parsed time of a record, or None if it has no usable timestamp."""
    try:
        return T(r["time"])
    except (KeyError, TypeError, ValueError):
        return None

def investigate(client):
    signal = client.get("signal")
    lineage = client.get("lineage")
    start = signal.get("component")
    onset = when(signal)
    if not start or onset is None:
        return {"incident": client.incident, "signal": signal, "scope": [], "hypotheses": [], "timeline": [], "secondary_findings": [],
                "flagged_content": [], "assumptions": [], "verdict": "inconclusive", "root_component": None, "failure_class": None,
                "severity": "unknown", "confidence": 0.0, "evidence": [], "causal_chain": [],
                "missing_evidence": ["The signal has no usable component name and timestamp, so no investigation window can be set"]}
    assumptions = []
    if start not in lineage:   # no dependency graph: every component that has data is a possible upstream cause
        seen = {r["component"] for kind in ("logs", "changes", "metrics") for r in client.get(kind)} - {start}
        lineage = {**lineage, start: {"upstream": sorted(seen), "criticality": "medium"}}
        assumptions.append("No dependency graph was provided; every component with data was treated as a possible upstream cause.")
    depth = upstream(lineage, start)
    history = client.get("history")
    errors, bad_metrics, candidates, timeline, flagged, measured, undated = [], [], [], [], [], [], []

    for comp, dist in depth.items():
        raw = [r for r in map(clean, client.get("logs", comp)) if r["level"] in ("ERROR", "WARN")]
        undated += [r["id"] for r in raw if when(r) is None]
        logs = [r for r in raw
                if r["level"] in ("ERROR", "WARN") and when(r) and onset - timedelta(hours=24) <= when(r) <= onset + timedelta(hours=1)]
        flagged += [r["id"] for r in logs if INJECTION.search(r["message"])]
        logs = [r for r in logs if not INJECTION.search(r["message"]) and not BENIGN.search(r["message"])]
        changes = [r for r in client.get("changes", comp) if when(r) and onset - timedelta(hours=72) <= when(r) <= onset]
        all_metrics = client.get("metrics", comp)
        measured += [r for r in all_metrics if has_baseline(r)]
        metrics = [r for r in all_metrics if deviates(r)]
        errors += [r for r in logs if r["level"] == "ERROR" and onset - when(r) <= timedelta(hours=6)]
        bad_metrics += metrics
        timeline += logs + changes + metrics
        for name, rule in KB.items():
            hit_logs = [r for r in logs if re.search(r"(?<!\w)(" + rule["logs"] + r")(?!\w)", r["message"], re.I)
                        and not SYMPTOM.search(r["message"])]
            hit_changes = [r for r in changes if r["type"] in rule["changes"]]
            if not hit_logs and not hit_changes:
                continue
            past = [h for h in history if h["component"] == comp and h["failure_class"] == name]
            parts = {"matching_logs": (0.5 if any(onset - when(r) <= timedelta(hours=6) for r in hit_logs) else 0.35) if hit_logs else 0, "preceding_change": (0.25 if any(onset - T(r["time"]) <= timedelta(hours=24) for r in hit_changes) else 0.12) if hit_changes else 0,
                     "metric_anomaly": 0.1 if metrics else 0, "upstream_origin": min(0.05 * dist, 0.1),
                     "past_incident": 0.05 if past else 0}
            score = sum(parts.values()) * rule.get("weight", 1.0)
            seen = min(T(r["time"]) for r in hit_logs + hit_changes).isoformat()
            candidates.append({"component": comp, "failure_class": name, "score": round(score, 3), "score_parts": parts, "first_seen": seen,
                               "evidence": [r["id"] for r in hit_logs + hit_changes + metrics + past]})

    candidates.sort(key=lambda c: -c["score"])
    if candidates:   # among near-equal hypotheses the earliest one is more likely the cause than a consequence
        close = [c for c in candidates if c["score"] >= candidates[0]["score"] - 0.1]
        if len(close) > 1:
            first = min(close, key=lambda c: c["first_seen"])
            first["score"] = round(first["score"] + 0.08, 3)
            candidates.sort(key=lambda c: -c["score"])
    criticality = lineage.get(start, {}).get("criticality", "medium")
    result = {"incident": client.incident, "signal": signal, "scope": list(depth),
              "hypotheses": candidates[:4], "missing_evidence": [], "assumptions": assumptions, "causal_chain": [], "secondary_findings": [], "flagged_content": flagged,
              "timeline": [{"time": r["time"], "id": r["id"], "component": r["component"]}
                           for r in sorted(timeline, key=lambda r: T(r["time"]))]}

    if not errors and not bad_metrics and (not measured or undated):
        why = ["No metric with a usable baseline, so the signal cannot be shown to be normal"] if not measured else []
        if undated:
            why.append(f"{len(undated)} warning/error log record(s) had no usable timestamp: " + ", ".join(undated[:5]))
        result.update(verdict="inconclusive", root_component=None, failure_class=None, severity="unknown", confidence=0.0,
                      evidence=[], missing_evidence=why)
        return result
    if not errors and not bad_metrics:
        result.update(verdict="false_alarm", root_component=None, failure_class=None, severity="none",
                      confidence=0.85, evidence=[r["id"] for r in client.evidence.values()
                                                 if r.get("component") == start and r["id"].startswith(("MET", "LOG"))])
        if not result["evidence"]:
            result.update(verdict="inconclusive", confidence=0.0, missing_evidence=["No logs or metrics for the alerted component"])
        return result

    best = candidates[0] if candidates else None
    result["severity"] = {"high": "SEV1", "medium": "SEV2", "low": "SEV3"}[criticality]
    if not best or best["score"] < 0.45:
        missing = ["Error log that names the failing operation", "A change record in the 24h before onset",
                   "Metrics for every upstream component"]
        if best:
            missing = [m for m, key in zip(missing, ("matching_logs", "preceding_change", "metric_anomaly"))
                       if not best["score_parts"][key]]
        result.update(verdict="inconclusive", root_component=best and best["component"],
                      failure_class=best and best["failure_class"], confidence=best["score"] if best else 0.1,
                      evidence=best["evidence"] if best else [r["id"] for r in errors + bad_metrics],
                      missing_evidence=missing)
        return result

    result["secondary_findings"] = [{"component": c["component"], "failure_class": c["failure_class"], "score": c["score"], "evidence": c["evidence"]}
                                    for c in candidates[1:] if c["score"] >= 0.45 and c["component"] != best["component"]][:3]
    rival = candidates[1]["score"] if len(candidates) > 1 else 0
    penalty = 0.15 if best["score"] - rival < 0.1 else 0
    gaps = [m for m, key in (("No change record found in the 24h before onset", "preceding_change"),
                             ("No metric anomaly recorded at the suspected component", "metric_anomaly"))
            if not best["score_parts"][key]]
    result["missing_evidence"] = gaps
    node = best["component"]
    parents = {p: c for c in depth for p in lineage.get(c, {}).get("upstream", []) if depth.get(p) == depth[c] + 1}
    chain = [node]
    while node != start and node in parents:
        node = parents[node]
        chain.append(node)
    result.update(verdict="incident", root_component=best["component"], failure_class=best["failure_class"],
                  confidence=round(max(min(best["score"], 0.95) - penalty, 0), 2), evidence=best["evidence"],
                  causal_chain=[f"{best['failure_class']} originates at {chain[0]}"]
                  + [f"{a} feeds {b}, so the failure propagates" for a, b in zip(chain, chain[1:])]
                  + [f"Alert fires on {start}: {signal['description']}"])
    return result
