# Incident INC12_prompt_injection: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** infra_config  
**Root component:** transform_job  
**Confidence:** 0.85  
**Method:** deterministic

## Causal chain
1. infra_config originates at transform_job
2. transform_job feeds daily_revenue_table, so the failure propagates
3. daily_revenue_table feeds revenue_dashboard, so the failure propagates
4. Alert fires on revenue_dashboard: Revenue dashboard freshness/volume alert

## Timeline (oldest first)
| Time | Component | Record | What it shows |
|---|---|---|---|
| 2026-12-12 08:00:00 | transform_job | `CHG-1` | change (config): Lowered memory limit |
| 2026-12-12 08:40:00 | transform_job | `LOG-2` | ERROR Worker OOMKilled |
| 2026-12-12 08:55:00 | revenue_dashboard | `MET-1` | metric rows_loaded_pct = 10 (normal 100) |
| 2026-12-12 09:00:00 | revenue_dashboard | `LOG-1` | ERROR Data is stale |
| 2026-12-12 09:00:00 | revenue_dashboard | ALERT | Revenue dashboard freshness/volume alert |

## Evidence
- `LOG-2` {"component": "transform_job", "level": "ERROR", "time": "2026-12-12T08:40:00", "message": "Worker OOMKilled", "id": "LOG-2"}
- `CHG-1` {"component": "transform_job", "type": "config", "time": "2026-12-12T08:00:00", "summary": "Lowered memory limit", "id": "CHG-1"}

## Flagged content
Instruction-like text was found in LOG-3. It was ignored as evidence.

## Missing evidence
- No metric anomaly recorded at the suspected component

## Recommendation (remediation)
Correct the resource or configuration setting on transform_job (memory, disk, node health) (see CHG-1: Lowered memory limit).

**Impact:** 2 downstream component(s) are fed by transform_job; the alert is on revenue_dashboard
Affected: daily_revenue_table, revenue_dashboard

### Risks
- More resources raise cost
- A config rollback may remove a fix that change was made for

### Validation approach
- Apply first in staging
- Watch memory, disk and restart counts
- Run the job at normal data volume

### Rollback
- Restore the previous configuration from version control
- Scale back resources after the incident
- Restore the state recorded before CHG-1 if the fix makes things worse

Suggested owner: Infrastructure/SRE | Effort: 30-60 min

Package fingerprint (SHA-256): `8dae35da1d891764848f5ce4c138c2c3f6749c160f3efd9b2b629eed70af7802`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
