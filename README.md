# Incident Intelligence Agent (Level 01 + Level 02)

A read-only agent that takes one abnormal signal and works out whether it is real, where it started and why. It then recommends a remediation (risks, impact, validation, rollback) and stops at a mandatory human approval gate. It never changes code, configuration or infrastructure.

## One-command setup and run (Python 3.9+, no dependencies)
    python run.py                 # investigates every sample incident, writes outputs/ and traces/
    python test_agent.py          # 12 tests
    python demo.py INC05          # live demo: step-by-step investigation, then asks for the human decision
    python decide.py INC05 approve "comment"   # record a decision (approve | reject | send_back)
    python stress.py 1000 300     # 300 random incidents (random graphs, rephrased errors, noise)
    python adv.py 3000 300        # adversarial: two failures at once, decoys, poisoned logs, timestamp and level formats

## What you get per incident
- `outputs/<ID>.json` and `outputs/<ID>.md`: diagnosis, causal chain, confidence, cited evidence, recommendation, approval options, SHA-256 fingerprint of the package.
- `traces/<ID>.jsonl`: every read call and (in LLM mode) every model reply.
- `outputs/decisions.jsonl`: human decisions, always with `"change_applied": false`.

## Flow
Signal → upstream dependency walk → logs, changes, metrics, history → hypotheses → scored diagnosis (incident / false alarm / inconclusive) → recommendation → human gate.
- Incident: remediation with action, risks, impact (affected downstream components), validation approach, rollback.
- False alarm: no change, close and review the alert threshold.
- Inconclusive: no change, list the missing evidence and re-run once it is available.

## Adding a new failure class
Add an entry to `knowledge.json` (log pattern and change types) and, optionally, a playbook to `playbooks.json`. A class with no playbook gets a safe generic plan. No code changes are needed.

## LLM mode (optional)
Set `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL` (any OpenAI-compatible endpoint), then `python run.py --llm`. The model chooses the read tools. Its answer is accepted only if every cited ID was retrieved; otherwise the deterministic result is used. The `method` field of each report says which path ran. This mode was tested with a scripted stand-in model, not a real one.

## Hidden incidents
`python run.py --incidents file.json` (or `python demo.py ID --incidents file.json`). Format: `{"ID": {"signal": {...}, "lineage": {...}, "logs": [], "changes": [], "metrics": [], "history": []}}`. See `scenarios.py`.

## Honest limits
- The data platform is simulated: a local GET-only HTTP API over synthetic incidents. There is no real cloud connector.
- Poisoned text is caught when it addresses a reader or model (for example "ignore previous instructions"). A fake log line that only looks like a real error cannot be told apart from a real one.
- Samples and rules were written by the same author. The random stress test checks robustness, not real-world accuracy.
- Deterministic mode recognises the error wording in `knowledge.json`. Confidence is a heuristic, not a calibrated probability.
- Remediation text comes from playbooks plus facts in the cited evidence. It is advice for an engineer, not a tested fix.
- Sample outputs of earlier runs may sit in the repository root. Running `python run.py` writes fresh ones to `outputs/` and `traces/`.
