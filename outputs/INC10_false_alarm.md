# Incident INC10_false_alarm: FALSE_ALARM

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** none  
**Failure domain:** none  
**Root component:** none  
**Confidence:** 0.85  
**Method:** deterministic

## Causal chain

## Evidence
- `LOG-1` {"component": "revenue_dashboard", "level": "INFO", "time": "2026-12-10T09:00:00", "message": "Refresh completed", "id": "LOG-1"}
- `MET-1` {"component": "revenue_dashboard", "name": "rows_loaded_pct", "value": 98, "baseline": 100, "time": "2026-12-10T08:55:00", "id": "MET-1"}

## Missing evidence

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
