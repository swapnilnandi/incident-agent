# Incident INC08: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** data_quality  
**Root component:** orders_ingest  
**Confidence:** 0.85  
**Method:** deterministic

## Causal chain
1. data_quality originates at orders_ingest
2. orders_ingest feeds transform_job, so the failure propagates
3. transform_job feeds daily_revenue_table, so the failure propagates
4. daily_revenue_table feeds revenue_dashboard, so the failure propagates
5. Alert fires on revenue_dashboard: Revenue dashboard freshness/volume alert

## Evidence
- `LOG-2` {"component": "orders_ingest", "level": "ERROR", "time": "2026-12-08T08:40:00", "message": "Source delivered empty file, zero rows", "id": "LOG-2"}
- `CHG-1` {"component": "orders_ingest", "type": "source_data", "time": "2026-12-08T08:00:00", "summary": "Vendor export changed", "id": "CHG-1"}

## Missing evidence
- No metric anomaly recorded at the suspected component

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
