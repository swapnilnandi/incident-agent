"""Generic investigation: observe -> detect -> hypothesise -> gather evidence -> diagnose."""
import json, pathlib, re
from datetime import datetime, timedelta

KB = json.loads((pathlib.Path(__file__).parent / "knowledge.json").read_text())
T = datetime.fromisoformat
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
    return abs(m["value"] - m["baseline"]) > 0.3 * max(abs(m["baseline"]), 1)

def investigate(client):
    signal = client.get("signal")
    lineage = client.get("lineage")
    start, onset = signal["component"], T(signal["time"])
    depth = upstream(lineage, start)
    history = client.get("history")
    errors, bad_metrics, candidates, timeline = [], [], [], []

    for comp, dist in depth.items():
        logs = [r for r in client.get("logs", comp)
                if r["level"] in ("ERROR", "WARN") and onset - timedelta(hours=6) <= T(r["time"]) <= onset + timedelta(hours=1)]
        changes = [r for r in client.get("changes", comp) if onset - timedelta(hours=24) <= T(r["time"]) <= onset]
        metrics = [r for r in client.get("metrics", comp) if deviates(r)]
        errors += [r for r in logs if r["level"] == "ERROR"]
        bad_metrics += metrics
        timeline += logs + changes + metrics
        for name, rule in KB.items():
            hit_logs = [r for r in logs if re.search(r"(?<!\w)(" + rule["logs"] + r")(?!\w)", r["message"], re.I)
                        and not SYMPTOM.search(r["message"])]
            hit_changes = [r for r in changes if r["type"] in rule["changes"]]
            if not hit_logs and not hit_changes:
                continue
            past = [h for h in history if h["component"] == comp and h["failure_class"] == name]
            parts = {"matching_logs": 0.5 if hit_logs else 0, "preceding_change": 0.25 if hit_changes else 0,
                     "metric_anomaly": 0.1 if metrics else 0, "upstream_origin": min(0.05 * dist, 0.1),
                     "past_incident": 0.05 if past else 0}
            score = sum(parts.values()) * rule.get("weight", 1.0)
            candidates.append({"component": comp, "failure_class": name, "score": round(score, 3), "score_parts": parts,
                               "evidence": [r["id"] for r in hit_logs + hit_changes + metrics + past]})

    candidates.sort(key=lambda c: -c["score"])
    criticality = lineage.get(start, {}).get("criticality", "medium")
    result = {"incident": client.incident, "signal": signal, "scope": list(depth),
              "hypotheses": candidates[:4], "missing_evidence": [], "causal_chain": [],
              "timeline": [{"time": r["time"], "id": r["id"], "component": r["component"]}
                           for r in sorted(timeline, key=lambda r: T(r["time"]))]}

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

    rival = candidates[1]["score"] if len(candidates) > 1 else 0
    penalty = 0.15 if best["score"] - rival < 0.1 else 0
    gaps = [m for m, key in (("No change record found in the 24h before onset", "preceding_change"),
                             ("No metric anomaly recorded at the suspected component", "metric_anomaly"))
            if not best["score_parts"][key]]
    result["missing_evidence"] = gaps
    path, node = [start], best["component"]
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
