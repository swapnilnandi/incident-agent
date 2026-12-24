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

## Evidence
- `LOG-2` {"component": "transform_job", "level": "ERROR", "time": "2026-12-12T08:40:00", "message": "Worker OOMKilled", "id": "LOG-2"}
- `CHG-1` {"component": "transform_job", "type": "config", "time": "2026-12-12T08:00:00", "summary": "Lowered memory limit", "id": "CHG-1"}

## Missing evidence
- No metric anomaly recorded at the suspected component

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
