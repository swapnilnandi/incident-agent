# Incident INC01: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** data_pipeline  
**Root component:** orders_ingest  
**Confidence:** 0.77  
**Method:** deterministic

## Causal chain
1. data_pipeline originates at orders_ingest
2. orders_ingest feeds transform_job, so the failure propagates
3. transform_job feeds daily_revenue_table, so the failure propagates
4. daily_revenue_table feeds revenue_dashboard, so the failure propagates
5. Alert fires on revenue_dashboard: Revenue dashboard freshness/volume alert

## Timeline (oldest first)
| Time | Component | Record | What it shows |
|---|---|---|---|
| 2026-12-01 08:00:00 | orders_ingest | `CHG-1` | change (pipeline): Moved ingest schedule |
| 2026-12-01 08:40:00 | orders_ingest | `LOG-2` | ERROR Task failed: sensor timed out |
| 2026-12-01 08:55:00 | revenue_dashboard | `MET-1` | metric rows_loaded_pct = 10 (normal 100) |
| 2026-12-01 09:00:00 | revenue_dashboard | `LOG-1` | ERROR Data is stale |
| 2026-12-01 09:00:00 | revenue_dashboard | ALERT | Revenue dashboard freshness/volume alert |

## Evidence
- `LOG-2` {"component": "orders_ingest", "level": "ERROR", "time": "2026-12-01T08:40:00", "message": "Task failed: sensor timed out", "id": "LOG-2"}
- `CHG-1` {"component": "orders_ingest", "type": "pipeline", "time": "2026-12-01T08:00:00", "summary": "Moved ingest schedule", "id": "CHG-1"}

## Missing evidence
- No metric anomaly recorded at the suspected component

## Recommendation (remediation)
Re-run the failed orders_ingest job after confirming its schedule, dependencies and retry settings; correct the orchestration change (see CHG-1: Moved ingest schedule).

**Impact:** 3 downstream component(s) are fed by orders_ingest; the alert is on revenue_dashboard
Affected: daily_revenue_table, revenue_dashboard, transform_job

### Risks
- Re-running can double-load data if the job is not idempotent
- Re-running can compete with the next scheduled run

### Validation approach
- Run once in a staging or dry-run mode
- Check row counts against the previous successful run
- Confirm the next scheduled run completes

### Rollback
- Stop the re-run and restore the previous schedule
- Delete or quarantine partial loads using the run ID
- Restore the state recorded before CHG-1 if the fix makes things worse

Suggested owner: Data platform on-call | Effort: 30-60 min

Package fingerprint (SHA-256): `2d8a8aaafe17d91484ca23ef378aaf191e3810edece156d545231ce8edab657b`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
