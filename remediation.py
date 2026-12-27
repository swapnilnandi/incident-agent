"""Level 2: turn a diagnosis into a recommendation and an approval package. Advice only; nothing is executed."""
import hashlib, json, pathlib

PLAYBOOKS = json.loads((pathlib.Path(__file__).parent / "playbooks.json").read_text(encoding="utf-8"))

def downstream(lineage, root):
    """Components that depend, directly or indirectly, on root."""
    hit, grew = {root}, True
    while grew:
        grew = False
        for comp, info in lineage.items():
            if comp not in hit and hit & set(info.get("upstream", [])):
                hit.add(comp); grew = True
    return sorted(hit - {root})

def recommend(result, client):
    verdict = result["verdict"]
    lineage = client.get("lineage")
    ev = {i: client.evidence[i] for i in result["evidence"] if i in client.evidence}
    if verdict == "false_alarm":
        rec = {"type": "no_remediation", "action": "No change. Close the alert and review the alert threshold with its owner.",
               "risks": ["Closing a real incident by mistake if evidence is incomplete"],
               "impact": {"components_affected": [], "business": "None expected"},
               "validation": ["Re-check the metric after one more schedule cycle"], "rollback": ["Not applicable: nothing is changed"]}
    elif verdict == "inconclusive":
        rec = {"type": "gather_evidence", "action": "Do not change anything yet. Collect the missing evidence listed below, then re-run the investigation.",
               "risks": ["Delay while the incident continues", "Acting on weak evidence could change the wrong system"],
               "impact": {"components_affected": downstream(lineage, result["root_component"]) if result["root_component"] else [],
                          "business": "Unknown until the cause is confirmed"},
               "validation": ["Re-run the agent once the missing evidence is available"], "rollback": ["Not applicable: nothing is changed"]}
    else:
        root, cls = result["root_component"], result["failure_class"]
        book = PLAYBOOKS.get(cls, PLAYBOOKS["_unclassified"])
        change = next((r for r in ev.values() if r["id"].startswith("CHG")), None)
        from engine import INJECTION
        text = str(change.get("summary", ""))[:120] if change else ""
        if INJECTION.search(text):
            text = "[instruction-like text removed]"
        note = f" (see {change['id']}: {text})" if change else ""
        affected = downstream(lineage, root)
        sev = result["severity"]
        metric = next((r for r in ev.values() if r["id"].startswith("MET")), None)
        validation = list(book["validation"])
        if metric:
            validation.append(f"Confirm metric {metric['name']} on {metric['component']} returns to about {metric['baseline']} (now {metric['value']})")
        rollback = list(book["rollback"])
        if change:
            rollback.append(f"Restore the state recorded before {change['id']} if the fix makes things worse")
        rec = {"type": "remediation", "action": book["action"].format(component=root, change=note),
               "owner_suggestion": book["owner"], "effort_estimate": book["effort"], "risks": book["risks"],
               "impact": {"components_affected": affected, "count": len(affected), "severity": sev,
                          "business": f"{len(affected)} downstream component(s) are fed by {root}; the alert is on {result['signal']['component']}"},
               "validation": validation, "rollback": rollback,
               "evidence_cited": [i for i in ev]}
        if not change:
            rec["caveat"] = "No change record was found, so the trigger is unconfirmed. Treat this as a lower-confidence recommendation."
    rec["executed"] = False
    result["recommendation"] = rec
    result["package_sha256"] = fingerprint(result)
    return rec

def fingerprint(result):
    body = json.dumps({k: result[k] for k in ("incident", "verdict", "root_component", "failure_class", "confidence", "evidence", "recommendation")},
                      sort_keys=True)
    return hashlib.sha256(body.encode()).hexdigest()
