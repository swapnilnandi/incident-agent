# Incident INC03: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** sql_transformation  
**Root component:** transform_job  
**Confidence:** 0.9  
**Method:** rules + llm agree (citations verified)

## Causal chain
1. CHG-1
2. LOG-2
3. LOG-1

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

Package fingerprint (SHA-256): `ba6d2537639b3dc5ae27cf02fb3917d9d1a6d5863402ed306ad1e253cea9e6f2`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
