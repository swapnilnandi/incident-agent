# Design document

## Flow
Signal → dependency walk (upstream of the alert) → collect logs (-6h to +1h), changes (-24h), metrics, past incidents → one hypothesis per component and failure class → score → diagnose, false alarm, or inconclusive → approval package (human gate).

## Components
| File | Role |
|---|---|
| simulator.py | GET-only platform API, read client, masking, evidence IDs, trace |
| engine.py | Reusable investigation loop |
| knowledge.json | Failure classes as data; add an entry to support a new class |
| llm.py | Optional model-driven investigation and citation verifier |
| report.py | JSON and Markdown approval package |

## Scoring
Matching log 0.50, preceding change 0.25, metric anomaly 0.10, distance upstream up to 0.10, past incident 0.05, times a class weight (0.8 for generic pipeline failures). Below 0.55: inconclusive. A rival within 0.10 lowers confidence by 0.15. No errors and no metric more than 30% from baseline: false alarm.

## Safety
- Read-only: the client only issues GET and the simulator implements no write method.
- Data is never instruction: rules only pattern-match text; the LLM prompt marks tool results as untrusted.
- Secrets, emails and long numbers are masked before the agent or model sees them (pattern-based, so not exhaustive).
- Every report ends at PENDING_HUMAN_REVIEW.
- No incident IDs or expected answers are read by the agent.

## Next (Level 02)
Remediation with risk, impact, validation and rollback; real read-only connectors; wider evaluation.
