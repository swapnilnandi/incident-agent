# Incident INC07: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** api_dependency  
**Root component:** orders_api  
**Confidence:** 0.85  
**Method:** deterministic

## Causal chain
1. api_dependency originates at orders_api
2. orders_api feeds orders_ingest, so the failure propagates
3. orders_ingest feeds transform_job, so the failure propagates
4. transform_job feeds daily_revenue_table, so the failure propagates
5. daily_revenue_table feeds revenue_dashboard, so the failure propagates
6. Alert fires on revenue_dashboard: Revenue dashboard freshness/volume alert

## Evidence
- `LOG-2` {"component": "orders_api", "level": "ERROR", "time": "2026-12-07T08:40:00", "message": "HTTP 429 Too Many Requests", "id": "LOG-2"}
- `CHG-1` {"component": "orders_api", "type": "dependency", "time": "2026-12-07T08:00:00", "summary": "Polling interval 60s to 1s", "id": "CHG-1"}

## Missing evidence
- No metric anomaly recorded at the suspected component

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
