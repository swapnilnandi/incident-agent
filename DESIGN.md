# Design document

## Flow
Signal → dependency walk upstream of the alert → logs (-24h to +1h; full weight within 6h), changes (-72h; full weight within 24h), metrics, history → one hypothesis per component and failure class → score → verdict → recommendation → approval package → human decision.

## Files
| File | Role |
|---|---|
| simulator.py | GET-only platform API; read client with masking, evidence IDs and trace |
| engine.py | Reusable investigation loop and scoring |
| knowledge.json | Failure classes as data |
| playbooks.json | Remediation templates per class (action, risks, validation, rollback, owner) |
| normalize.py | Converts other field names and graph formats to the canonical shape |
| remediation.py | Builds the recommendation from the diagnosis, evidence and dependency graph; fingerprints the package |
| llm.py | Optional model-driven investigation with a citation verifier |
| report.py | JSON and Markdown approval package |
| decide.py, demo.py | Human gate and live demo |

## Diagnosis scoring
Matching log 0.50, preceding change 0.25, metric anomaly 0.10, distance upstream up to 0.10, past incident 0.05, times a class weight. Below 0.45: inconclusive. A close rival lowers confidence by 0.15. Log lines that only describe an upstream consequence are ignored as causes. No errors and no metric more than 30% from baseline: false alarm.

## Remediation
The playbook for the diagnosed class gives the action, risks, validation and rollback. Specifics come from retrieved evidence: the cited change record is named in the action and the rollback, the cited metric becomes a validation target, and the affected components come from the dependency graph. Weak evidence gives no change, only a list of what to collect. A missing change record adds a caveat. Every package carries a SHA-256 fingerprint so a decision refers to exact content.

## Safety
- Read-only: only GET requests exist; the simulator implements no write method; a test checks refusal.
- No executor: no code path applies a change. `decide.py` only appends a decision with `change_applied: false`.
- Data is never instruction: rules only pattern-match text; the LLM prompt marks tool results as untrusted.
- Secrets, emails and long numbers are masked before the agent or model sees them (pattern-based, not exhaustive).
- Every root-cause and recommendation claim cites IDs of records the agent retrieved (tested).
- No incident IDs or expected answers are read by the agent.

## Evaluation
12 hand-written incidents (9 failure classes, false alarm, weak evidence, prompt injection) and a random generator (`stress.py`): 300 of 300 and 500 of 500 correct on seeds not used to tune. An adversarial generator (`adv.py`: two failures, decoys, poisoned logs, format variants) scored about 99.5% on 1,200 unseen cases. Both were written by the same author as the rules.

## Robustness
Timestamps with Z or offsets and level names such as critical or warning are normalised. Log lines that report a resolved problem (retry succeeded) are ignored. Lines that address a reader or model are quarantined, listed as flagged content and never used as evidence; change summaries are truncated and screened before they appear in a package. Among near-equal hypotheses the earliest is preferred (+0.08). Other hypotheses above the threshold are listed as secondary findings (concurrent failures). More secret formats are masked (bearer tokens, JWTs, cloud keys, private keys, phone numbers).

## Input formats and the LLM path
`normalize.py` maps common field names to the canonical shape, so differently shaped incident data still works. `test_extra.py` runs the LLM mode against a local fake OpenAI-compatible server to check the real HTTP path, retries on malformed JSON, unknown tool names, and rejection of invented or off-target citations. It was also run against a real hosted model (see README, Real-model results).

## Known gaps
Simulated platform; keyword-based patterns; heuristic confidence; the model path has only been run on the 12 sample incidents, and the rules for combining model and rules were tuned on those runs.
