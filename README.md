# Incident Intelligence Agent (Level 01: Observe → Detect → Diagnose)

Read-only agent that takes one abnormal signal and reports whether it is real, where it started, why, with what confidence and on what evidence.

## Run (Python 3.9+, no dependencies)
    python run.py
    python test_agent.py

Reports go to `outputs/` (JSON and Markdown), traces to `traces/`.

## LLM mode (optional)
Set `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL` for any OpenAI-compatible endpoint, then `python run.py --llm`.
The model picks the read tools. Its answer is accepted only if every cited ID was retrieved; otherwise the deterministic result is used.
This mode is tested with a scripted stand-in model. The `method` field of each report says which path produced it.

## Hidden incidents
    python run.py --incidents file.json
Format: `{"ID": {"signal": {...}, "lineage": {...}, "logs": [], "changes": [], "metrics": [], "history": []}}` (see `scenarios.py`).

## Honest limits
- The data platform is simulated: a local GET-only HTTP API over synthetic incidents. No real cloud connector yet.
- The sample incidents and detection patterns were written together, and one weight was tuned on them. The sample score is a smoke test, not a measure of accuracy on unseen incidents.
- Deterministic mode only recognises wording covered by `knowledge.json`. Confidence is a heuristic score, not a calibrated probability.

Note: all source files sit in the repository root. Sample reports (INCxx.json/.md) and traces (INCxx.jsonl) in the root are outputs of a previous run; running run.py writes fresh ones to outputs/ and traces/.
