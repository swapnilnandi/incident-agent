# Incident INC04: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** cloud_service  
**Root component:** daily_revenue_table  
**Confidence:** 0.8  
**Method:** deterministic

## Causal chain
1. cloud_service originates at daily_revenue_table
2. daily_revenue_table feeds revenue_dashboard, so the failure propagates
3. Alert fires on revenue_dashboard: Revenue dashboard freshness/volume alert

## Evidence
- `LOG-2` {"component": "daily_revenue_table", "level": "ERROR", "time": "2026-12-04T08:40:00", "message": "BigQuery 503 Service Unavailable", "id": "LOG-2"}
- `CHG-1` {"component": "daily_revenue_table", "type": "cloud_config", "time": "2026-12-04T08:00:00", "summary": "Moved dataset region", "id": "CHG-1"}

## Missing evidence
- No metric anomaly recorded at the suspected component

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
