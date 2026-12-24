# Incident INC09: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** code_defect  
**Root component:** transform_job  
**Confidence:** 0.85  
**Method:** deterministic

## Causal chain
1. code_defect originates at transform_job
2. transform_job feeds daily_revenue_table, so the failure propagates
3. daily_revenue_table feeds revenue_dashboard, so the failure propagates
4. Alert fires on revenue_dashboard: Revenue dashboard freshness/volume alert

## Evidence
- `LOG-2` {"component": "transform_job", "level": "ERROR", "time": "2026-12-09T08:40:00", "message": "Traceback: KeyError 'currency'", "id": "LOG-2"}
- `CHG-1` {"component": "transform_job", "type": "code", "time": "2026-12-09T08:00:00", "summary": "Refactored currency parser", "id": "CHG-1"}

## Missing evidence
- No metric anomaly recorded at the suspected component

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
