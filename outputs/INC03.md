# Incident INC03: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** sql_transformation  
**Root component:** transform_job  
**Confidence:** 0.85  
**Method:** deterministic

## Causal chain
1. sql_transformation originates at transform_job
2. transform_job feeds daily_revenue_table, so the failure propagates
3. daily_revenue_table feeds revenue_dashboard, so the failure propagates
4. Alert fires on revenue_dashboard: Revenue dashboard freshness/volume alert

## Timeline (oldest first)
| Time | Component | Record | What it shows |
|---|---|---|---|
| 2026-12-03 08:00:00 | transform_job | `CHG-1` | change (sql): New margin formula |
| 2026-12-03 08:40:00 | transform_job | `LOG-2` | ERROR Query failed: division by zero |
| 2026-12-03 08:55:00 | revenue_dashboard | `MET-1` | metric rows_loaded_pct = 10 (normal 100) |
| 2026-12-03 09:00:00 | revenue_dashboard | `LOG-1` | ERROR Data is stale |
| 2026-12-03 09:00:00 | revenue_dashboard | ALERT | Revenue dashboard freshness/volume alert |

## Evidence
- `LOG-2` {"component": "transform_job", "level": "ERROR", "time": "2026-12-03T08:40:00", "message": "Query failed: division by zero", "id": "LOG-2"}
- `CHG-1` {"component": "transform_job", "type": "sql", "time": "2026-12-03T08:00:00", "summary": "New margin formula", "id": "CHG-1"}

## Missing evidence
- No metric anomaly recorded at the suspected component

## Recommendation (remediation)
Fix the failing transformation logic in transform_job (guard divisions and casts, check join keys) (see CHG-1: New margin formula).

**Impact:** 2 downstream component(s) are fed by transform_job; the alert is on revenue_dashboard
Affected: daily_revenue_table, revenue_dashboard

### Risks
- A logic fix changes numbers that reports already use
- Backfills can be slow and expensive

### Validation approach
- Run the corrected query on a small date range
- Compare results with the last good run
- Check for nulls, duplicates and totals

### Rollback
- Revert the query to the previous version
- Restore the output table from a snapshot
- Restore the state recorded before CHG-1 if the fix makes things worse

Suggested owner: Analytics engineering | Effort: 1-3 hours

Package fingerprint (SHA-256): `ab97c94c862f75ece2fd5ad3a81a6d1d2f704477e0ce0c43ae9e1e948c5533db`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
