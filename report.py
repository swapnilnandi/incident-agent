import json

def write(result, client, out):
    result["approval"] = {"status": "PENDING_HUMAN_REVIEW", "options": ["approve", "reject", "send_back"],
                          "changes_applied": "none (read-only agent)",
                          "remediation": "Not part of Level 1"}
    result["evidence_records"] = [client.evidence[i] for i in result["evidence"]]
    name = out / result["incident"]
    name.with_suffix(".json").write_text(json.dumps(result, indent=2))
    lines = [f"# Incident {result['incident']}: {result['verdict'].upper()}", "",
             f"**Alert:** {result['signal']['description']}",
             f"**Severity:** {result['severity']}  ",
             f"**Failure domain:** {result['failure_class'] or 'none'}  ",
             f"**Root component:** {result['root_component'] or 'none'}  ",
             f"**Confidence:** {result['confidence']}  ", f"**Method:** {result['method']}", "",
             "## Causal chain"] + [f"{n}. {s}" for n, s in enumerate(result["causal_chain"], 1)]
    lines += ["", "## Evidence"] + [f"- `{r['id']}` {json.dumps(r)}" for r in result["evidence_records"]]
    lines += ["", "## Missing evidence"] + [f"- {m}" for m in result["missing_evidence"]]
    lines += ["", "## Decision", "[ ] Approve  [ ] Reject  [ ] Send back"]
    name.with_suffix(".md").write_text("\n".join(lines) + "\n")
