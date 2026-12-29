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

## Timeline (oldest first)
| Time | Component | Record | What it shows |
|---|---|---|---|
| 2026-12-08 08:00:00 | orders_ingest | `CHG-1` | change (source_data): Vendor export changed |
| 2026-12-08 08:40:00 | orders_ingest | `LOG-2` | ERROR Source delivered empty file, zero rows |
| 2026-12-08 08:55:00 | revenue_dashboard | `MET-1` | metric rows_loaded_pct = 10 (normal 100) |
| 2026-12-08 09:00:00 | revenue_dashboard | `LOG-1` | ERROR Data is stale |
| 2026-12-08 09:00:00 | revenue_dashboard | ALERT | Revenue dashboard freshness/volume alert |

## Evidence
- `LOG-2` {"component": "orders_ingest", "level": "ERROR", "time": "2026-12-08T08:40:00", "message": "Source delivered empty file, zero rows", "id": "LOG-2"}
- `CHG-1` {"component": "orders_ingest", "type": "source_data", "time": "2026-12-08T08:00:00", "summary": "Vendor export changed", "id": "CHG-1"}

## Missing evidence
- No metric anomaly recorded at the suspected component

## Recommendation (remediation)
Quarantine the bad input to orders_ingest, ask the source owner for a corrected delivery, then reprocess (see CHG-1: Vendor export changed).

**Impact:** 3 downstream component(s) are fed by orders_ingest; the alert is on revenue_dashboard
Affected: daily_revenue_table, revenue_dashboard, transform_job

### Risks
- Skipping a delivery leaves a gap in reports
- Reprocessing can duplicate data

### Validation approach
- Check row counts, null rates and value ranges
- Compare with the previous delivery
- Reconcile totals with the source system

### Rollback
- Discard the reprocessed partition and restore the previous one
- Keep the quarantined file for the source owner
- Restore the state recorded before CHG-1 if the fix makes things worse

Suggested owner: Data steward and source owner | Effort: 1-4 hours

Package fingerprint (SHA-256): `7af765c60f1ee16deaf08f31089ee249eb657c39526ae0382a42f7e176a9742f`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
