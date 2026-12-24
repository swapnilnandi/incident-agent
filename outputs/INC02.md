# Incident INC02: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** schema_contract  
**Root component:** orders_api  
**Confidence:** 0.85  
**Method:** deterministic

## Causal chain
1. schema_contract originates at orders_api
2. orders_api feeds orders_ingest, so the failure propagates
3. orders_ingest feeds transform_job, so the failure propagates
4. transform_job feeds daily_revenue_table, so the failure propagates
5. daily_revenue_table feeds revenue_dashboard, so the failure propagates
6. Alert fires on revenue_dashboard: Revenue dashboard freshness/volume alert

## Evidence
- `LOG-2` {"component": "orders_api", "level": "ERROR", "time": "2026-12-02T08:40:00", "message": "Schema mismatch: missing required field order_total", "id": "LOG-2"}
- `CHG-1` {"component": "orders_api", "type": "schema", "time": "2026-12-02T08:00:00", "summary": "Renamed order_total to total", "id": "CHG-1"}

## Missing evidence
- No metric anomaly recorded at the suspected component

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
