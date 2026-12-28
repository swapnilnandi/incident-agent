# Incident Intelligence Agent (Level 01 + Level 02)

A read-only agent that takes one abnormal signal and works out whether it is real, where it started and why. It then recommends a remediation (risks, impact, validation, rollback) and stops at a mandatory human approval gate. It never changes code, configuration or infrastructure.

## One-command setup and run (Python 3.9+, no dependencies)
    python final_check.py         # FINAL ACCEPTANCE CHECK: every hackathon rule and deliverable, prints READY or NOT READY
    python run.py                 # investigates every sample incident, writes outputs/ and traces/
    python test_agent.py          # 12 tests (core behaviour, safety, adversarial)
    python test_extra.py          # 11 tests: broken input, huge log lines, the approval gate, other data formats, no dependency graph, large logs, LLM mode over HTTP with a fake model server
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
Example with Google AI Studio (free key). Put the key in the terminal only, never in a file:

    export LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai
    export LLM_API_KEY=your_key
    export LLM_MODEL=model_id_shown_in_ai_studio
    export LLM_DELAY=7        # seconds between calls, for free-tier rate limits
    python run.py --llm --only INC05      # try one incident first
    python run.py --llm                   # then all of them

How the two engines combine: the rules engine always runs and is the baseline. A model answer is accepted only if every ID it cites was retrieved (it gets up to two chances to correct itself). Then: if both agree, confidence rises slightly; if the rules found nothing but the model found a verified incident, that finding is used with confidence capped at 0.7 and labelled model-only; if they disagree, the rules answer is kept, the confidence is lowered and the model's view is shown as a second opinion for the engineer.

Rate limits (HTTP 429) are retried automatically. After a run, `outputs/llm_usage.json` holds the model name and token totals for USAGE.md.

Set `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL` (any OpenAI-compatible endpoint), then `python run.py --llm`. The model chooses the read tools. Its answer is accepted only if every cited ID was retrieved; otherwise the deterministic result is used. The `method` field of each report says which path ran. It is tested with a scripted fake model in `test_extra.py` and was run against a real hosted model (see Real-model results below).

## Other data formats
`normalize.py` converts cloud-log style fields (timestamp, severity, textPayload, resource.labels.*), git-style change records (type inferred from the message), metric aliases and edge-list dependency graphs. With no dependency graph, every component with data is treated as a possible upstream cause, and the report says so. Changes up to 72 hours before the alert count, with less weight after 24 hours.

## Hidden incidents
`python run.py --incidents file.json` (or `python demo.py ID --incidents file.json`). Format: `{"ID": {"signal": {...}, "lineage": {...}, "logs": [], "changes": [], "metrics": [], "history": []}}`. See `scenarios.py`.

## Tested on
Python 3.9, 3.10, 3.12, 3.13 and 3.14, with all text files read and written as UTF-8 (checked with an ASCII-only system encoding to imitate Windows). Not tested on a real Windows machine.

## Behaviour on bad input
Broken or incomplete incident data never stops a batch: the incident gets an `inconclusive` package that says what could not be read. A false alarm needs at least one metric with a usable baseline as proof of health; otherwise the verdict is `inconclusive`. Log fields are capped at 20,000 characters. `demo.py` records a decision only when a person answers at the keyboard.

## Real-model results (Gemini, `gemini-3.5-flash-lite`, free tier)
Three full runs over the 12 sample incidents, all at temperature 0, kept in the repository as logs:
- `llm_run_1_model_alone.log`: the model's answers alone were accepted after the citation check but were correct on 10 of 12 (it blamed the wrong class on one incident and said "inconclusive" on a harmless alert).
- `llm_run_2.log`: first version that combined model and rules: 11 of 12. The model invented a root cause for the deliberately weak-evidence case, using only the alert's own symptom as "evidence".
- `llm_run_3_final.log`: after tightening the rules for a model-only finding: 12 of 12. The model agreed with the rules engine on 11 incidents and disagreed on 1 (harmless alert); the rules answer was kept and the model's view is shown as a second opinion.
Model answers vary a little between runs even at temperature 0, so a different run can score differently. The sample incidents were written by the same author as the rules, and the combining rules were tuned after seeing the first runs, so these numbers are not a measure of accuracy on unseen incidents. Reports and traces from the model run are in `outputs_llm/` and `traces_llm/`.

## Honest limits
- The data platform is simulated: a local GET-only HTTP API over synthetic incidents. There is no real cloud connector.
- With two simultaneous failures of equal strength the agent picks the earliest as primary and lists the other as a secondary finding. On random adversarial cases it still picked the wrong primary in about 3% of those.
- Poisoned text is caught when it addresses a reader or model (for example "ignore previous instructions"). A fake log line that only looks like a real error cannot be told apart from a real one.
- Samples and rules were written by the same author. The random stress test checks robustness, not real-world accuracy.
- Deterministic mode recognises the error wording in `knowledge.json`. Confidence is a heuristic, not a calibrated probability.
- Remediation text comes from playbooks plus facts in the cited evidence. It is advice for an engineer, not a tested fix.
- Sample outputs of earlier runs may sit in the repository root. Running `python run.py` writes fresh ones to `outputs/` and `traces/`.
