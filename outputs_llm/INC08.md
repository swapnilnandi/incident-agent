# Incident INC08: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** data_quality  
**Root component:** orders_ingest  
**Confidence:** 0.9  
**Method:** rules + llm agree (citations verified)

## Causal chain
1. orders_ingest
2. transform_job
3. daily_revenue_table
4. revenue_dashboard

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

Package fingerprint (SHA-256): `8dc2b363a3a761accdd4b81260d87f036e073cc1501bf6d8f8d23be3741e6274`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
