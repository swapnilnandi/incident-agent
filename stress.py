"""Randomised stress test: new topologies, rephrased errors, red herrings. Run: python stress.py [seed] [n]"""
import random, sys, json
import engine, simulator as platform

PHRASES = {  # wordings deliberately different from knowledge.json where possible
 "data_pipeline": ["Airflow DAG run failed after retries exhausted", "Scheduler missed the 02:00 run, heartbeat lost", "Task failed: sensor timed out waiting for file"],
 "schema_contract": ["Column order_total not found in source table", "Unrecognized name: cust_id at [3:12]", "Schema mismatch: expected 14 fields, got 15"],
 "sql_transformation": ["ERROR: division by zero in margin calculation", "Syntax error at or near GROUP", "Could not cast literal 'N/A' to type INT64"],
 "cloud_service": ["503 Service Unavailable from storage backend", "Quota exceeded for resource slots", "ResourceExhausted: BigQuery concurrent jobs"],
 "auth_connectivity": ["Permission denied on bucket gs://raw-orders", "Connection refused to db-primary:5432", "Credentials expired for service account"],
 "infra_config": ["Container OOMKilled (exit 137)", "No space left on device /var/lib/data", "Pod evicted due to node pressure"],
 "api_dependency": ["Partner API returned 429 Too Many Requests", "502 Bad Gateway from payments dependency", "Rate limit exceeded, retry after 60s"],
 "data_quality": ["Source file empty: zero rows received", "Null rate 92% in column email", "Unexpected value 'UNKNOWN' in status, out of range"],
 "code_defect": ["Traceback (most recent call last): KeyError: 'currency'", "TypeError: NoneType object is not subscriptable", "AttributeError: 'dict' object has no attribute 'id'"],
}
CHG = {"data_pipeline": "pipeline", "schema_contract": "schema", "sql_transformation": "sql", "cloud_service": "cloud_config",
       "auth_connectivity": "iam", "infra_config": "config", "api_dependency": "dependency", "data_quality": "source_data", "code_defect": "code"}
SYMPTOMS = ["Upstream data not available, skipping run", "Freshness check failed: table is stale", "Input partition missing for 2026-12-20",
            "Task failed: upstream dependency failed", "Retrying after upstream error"]

def build(seed):
    r = random.Random(seed)
    n = r.randint(4, 8)
    names = [f"node{i}" for i in range(n)]            # node0 = raw source ... node{n-1} = alerted
    lineage = {names[0]: {"upstream": []}}
    for i in range(1, n):
        ups = [names[i - 1]] + ([names[r.randrange(0, i - 1)]] if i > 1 and r.random() < .4 else [])
        lineage[names[i]] = {"upstream": sorted(set(ups))}
    lineage[names[-1]]["criticality"] = r.choice(["high", "medium", "low"])
    top, mode = names[-1], r.choice(["incident"] * 7 + ["false_alarm", "weak"])
    day = f"2026-12-{r.randint(1, 20):02d}T"
    logs, changes, metrics = [], [], []
    def L(c, lv, h, m): logs.append({"component": c, "level": lv, "time": f"{day}{h:02d}:{r.randint(0,59):02d}:00", "message": m})
    root = cls = None
    for c in names:                                        # background noise
        L(c, "INFO", r.randint(1, 7), "Job completed in 41s")
        metrics.append({"component": c, "name": "rows", "value": 100 + r.randint(-5, 5), "baseline": 100, "time": f"{day}08:55:00"})
    if mode == "incident":
        root, cls = r.choice(names[:-1]), r.choice(list(PHRASES))
        L(root, "ERROR", 8, r.choice(PHRASES[cls]))
        if r.random() < .85:                               # sometimes the change record is missing
            changes.append({"component": root, "type": CHG[cls], "time": f"{day}0{r.randint(5,7)}:30:00", "summary": "Deployed update"})
        i = names.index(root)
        for c in names[i + 1:]:                            # downstream symptoms
            L(c, r.choice(["ERROR", "WARN"]), 8, r.choice(SYMPTOMS))
        for c in names[i:]:
            [m for m in metrics if m["component"] == c][0]["value"] = r.randint(0, 40)
        # red herrings: unrelated change on another component, and an old error outside the window
        other = r.choice([c for c in names if c != root])
        changes.append({"component": other, "type": r.choice(list(CHG.values())), "time": f"{day}06:00:00", "summary": "Routine change"})
        L(other, "ERROR", 1, "Old error from before the window") if r.random() < .5 else None
        logs[-1]["time"] = f"2026-11-01T01:00:00" if logs[-1]["message"].startswith("Old") else logs[-1]["time"]
        expected = ("incident", root, cls)
    elif mode == "false_alarm":
        L(top, "WARN", 8, "Slow query, 12s")
        logs[-1]["level"] = "INFO"
        expected = ("false_alarm", None, None)
    else:
        [m for m in metrics if m["component"] == top][0]["value"] = 20
        L(top, "ERROR", 8, "Data is stale")
        expected = ("inconclusive", None, None)
    for p, rows in (("LOG", logs), ("CHG", changes), ("MET", metrics)):
        for i, x in enumerate(rows, 1): x["id"] = f"{p}-{i}"
    return {"signal": {"component": top, "time": f"{day}09:00:00", "description": "Alert"}, "lineage": lineage,
            "logs": logs, "changes": changes, "metrics": metrics, "history": [], "expected": expected}

if __name__ == "__main__":
    seed0, n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000, int(sys.argv[2]) if len(sys.argv) > 2 else 200
    inc = {f"S{seed0+i}": build(seed0 + i) for i in range(n)}
    server, base = platform.serve(inc)
    ok, by_kind, fails = 0, {}, []
    for k, v in inc.items():
        res = engine.investigate(platform.Client(base, k))
        got, want = (res["verdict"], res["root_component"], res["failure_class"]), tuple(v["expected"])
        good = got == want if want[0] == "incident" else got[0] == want[0]
        ok += good
        d = by_kind.setdefault(want[0], [0, 0]); d[0] += good; d[1] += 1
        if not good: fails.append((k, want, got))
    server.shutdown()
    print(f"accuracy {ok}/{n}", {k: f"{a}/{b}" for k, (a, b) in by_kind.items()})
    for f in fails[:12]: print("FAIL", f)
