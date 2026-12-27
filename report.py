import json
import engine, remediation

def write(result, client, out):
    result["approval"] = {"status": "PENDING_HUMAN_REVIEW", "options": ["approve", "reject", "send_back"],
                          "changes_applied": "none (read-only agent)",
                          "gate": "A human must approve, reject or send back. No executor exists in this code."}
    result["evidence_records"] = [client.evidence[i] for i in result["evidence"]]
    clean = engine.scrub(result)
    result.clear(); result.update(clean)
    result["package_sha256"] = remediation.fingerprint(result)
    name = out / result["incident"]
    name.with_suffix(".json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    lines = [f"# Incident {result['incident']}: {result['verdict'].upper()}", "",
             f"**Alert:** {result['signal']['description']}",
             f"**Severity:** {result['severity']}  ",
             f"**Failure domain:** {result['failure_class'] or 'none'}  ",
             f"**Root component:** {result['root_component'] or 'none'}  ",
             f"**Confidence:** {result['confidence']}  ", f"**Method:** {result.get('method', 'deterministic')}", "",
             "## Causal chain"] + [f"{n}. {s}" for n, s in enumerate(result["causal_chain"], 1)]
    lines += ["", "## Evidence"] + [f"- `{r['id']}` {json.dumps(r)}" for r in result["evidence_records"]]
    if result.get("secondary_findings"):
        lines += ["", "## Other possible findings (review separately)"] + [f"- {s['failure_class']} at {s['component']} (score {s['score']}, evidence {', '.join(s['evidence'])})" for s in result["secondary_findings"]]
    if result.get("flagged_content"):
        lines += ["", "## Flagged content", "Instruction-like text was found in " + ", ".join(result["flagged_content"]) + ". It was ignored as evidence."]
    if result.get("model_second_opinion"):
        so = result["model_second_opinion"]
        lines += ["", "## Model second opinion (disagrees with the rules engine; review both)",
                  f"- verdict {so.get('verdict')}, root {so.get('root_component')}, class {so.get('failure_class')}, confidence {so.get('confidence')}, evidence {so.get('evidence')}"]
    if result.get("assumptions"):
        lines += ["", "## Assumptions"] + [f"- {a}" for a in result["assumptions"]]
    lines += ["", "## Missing evidence"] + [f"- {m}" for m in result["missing_evidence"]]
    rec = result["recommendation"]
    lines += ["", f"## Recommendation ({rec['type']})", rec["action"]]
    if rec.get("caveat"):
        lines += ["", f"**Caveat:** {rec['caveat']}"]
    lines += ["", f"**Impact:** {rec['impact']['business']}"]
    if rec["impact"].get("components_affected"):
        lines += [f"Affected: {', '.join(rec['impact']['components_affected'])}"]
    for title, key in (("Risks", "risks"), ("Validation approach", "validation"), ("Rollback", "rollback")):
        lines += ["", f"### {title}"] + [f"- {x}" for x in rec[key]]
    if rec.get("owner_suggestion"):
        lines += ["", f"Suggested owner: {rec['owner_suggestion']} | Effort: {rec['effort_estimate']}"]
    lines += ["", f"Package fingerprint (SHA-256): `{result['package_sha256']}`"]
    lines += ["", "## Decision", "[ ] Approve  [ ] Reject  [ ] Send back"]
    name.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
