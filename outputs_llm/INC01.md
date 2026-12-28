# Incident INC01: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** data_pipeline  
**Root component:** orders_ingest  
**Confidence:** 0.82  
**Method:** rules + llm agree (citations verified)

## Causal chain
1. CHG-1
2. LOG-2
3. LOG-1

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

Package fingerprint (SHA-256): `754ff762877e90f2af5b884a2eeae2adf938ea8f6510af82967afadbc0fd50cc`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
