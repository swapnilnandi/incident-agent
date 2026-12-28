#!/usr/bin/env python3
"""One command: python run.py   (add --llm after setting LLM_* variables)"""
import sys as _s
for _x in (_s.stdout, _s.stderr):
    getattr(_x, 'reconfigure', lambda **k: None)(encoding='utf-8', errors='replace')
import argparse, json, os, pathlib, time
import engine, llm, report, remediation
import simulator as platform
from scenarios import INCIDENTS

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--llm", action="store_true")
    p.add_argument("--incidents", help="JSON file of extra or hidden incidents")
    p.add_argument("--only")
    a = p.parse_args()
    incidents = json.loads(pathlib.Path(a.incidents).read_text(encoding="utf-8")) if a.incidents else INCIDENTS
    out, traces = pathlib.Path("outputs"), pathlib.Path("traces")
    out.mkdir(exist_ok=True); traces.mkdir(exist_ok=True)
    server, base = platform.serve(incidents)
    correct = scored = tokens = calls = llm_accepted = llm_tool_calls = 0
    llm_status = {}
    for name, inc in incidents.items():
        if a.only and name != a.only:
            continue
        t0 = time.time()
        client = platform.Client(base, name)
        try:
            result = engine.investigate(client)
        except Exception as exc:   # one malformed incident must never stop the batch
            result = {"incident": name, "signal": {"description": "unreadable"}, "scope": [], "hypotheses": [], "timeline": [],
                      "secondary_findings": [], "flagged_content": [], "assumptions": [], "verdict": "inconclusive",
                      "root_component": None, "failure_class": None, "severity": "unknown", "confidence": 0.0, "evidence": [],
                      "causal_chain": [], "missing_evidence": [f"The incident data could not be processed ({type(exc).__name__}: {str(exc)[:80]})"]}
        result["method"] = "deterministic"
        if a.llm:
            try:
                model_client = platform.Client(base, name)
                final, used = llm.investigate_llm(model_client)
                tokens += used
                llm_tool_calls += sum('tool' in s for s in model_client.trace)
                problem = llm.verify_reason(final, model_client)
                accepted = problem is None
                if accepted:
                    status = llm.reconcile(result, final, model_client.evidence)
                    result["method"] = {"agree": "rules + llm agree (citations verified)",
                                        "model_only": "llm (citations verified; rules engine had no match)",
                                        "disagree": "rules engine (llm disagreed: see second opinion)"}[status]
                    result["model"] = os.environ.get("LLM_MODEL")
                    llm_accepted += 1
                    llm_status[status] = llm_status.get(status, 0) + 1
                    client.evidence.update(model_client.evidence)
                else:
                    result["method"] = f"deterministic (LLM answer rejected: {problem})"
                client.trace += model_client.trace
            except Exception as e:
                result["method"] = f"deterministic (LLM failed: {type(e).__name__}: {str(e)[:100]})"
        remediation.recommend(result, client)
        report.write(result, client, out)
        calls += sum("tool" in s for s in client.trace)
        (traces / f"{name}.jsonl").write_text("".join(json.dumps(s) + "\n" for s in client.trace))
        got = (result["verdict"], result["root_component"], result["failure_class"])
        mark = ""
        if "expected" in inc:
            want = tuple(inc["expected"])
            ok = got == want if want[0] == "incident" else got[0] == want[0]
            correct += ok; scored += 1; mark = "PASS" if ok else "FAIL"
        print(f"{name:24} {got[0]:13} {str(got[1]):20} {str(got[2]):19} conf={result['confidence']} {mark} {time.time()-t0:.2f}s")
    server.shutdown()
    if a.llm:
        usage = {"model": os.environ.get("LLM_MODEL"), "endpoint_host": os.environ.get("LLM_BASE_URL", "").split("/")[2] if "//" in os.environ.get("LLM_BASE_URL", "") else None,
                 "incidents_run": len([n for n in incidents if not a.only or n == a.only]), "answers_accepted_after_verification": llm_accepted, "agreement_with_rules_engine": llm_status,
                 "total_tokens": tokens, "read_tool_calls_by_model": llm_tool_calls, "temperature": 0}
        (out / "llm_usage.json").write_text(json.dumps(usage, indent=2), encoding="utf-8")
        print("\nLLM usage:", json.dumps(usage))
    print(f"\nScore: {correct}/{scored} | read calls: {calls} | LLM tokens: {tokens}")

if __name__ == "__main__":
    main()
