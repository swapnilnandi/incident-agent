# Incident INC07: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** api_dependency  
**Root component:** orders_api  
**Confidence:** 0.9  
**Method:** rules + llm agree (citations verified)

## Causal chain
1. orders_api
2. orders_ingest
3. transform_job
4. daily_revenue_table
5. revenue_dashboard

## Evidence
- `LOG-2` {"component": "orders_api", "level": "ERROR", "time": "2026-12-07T08:40:00", "message": "HTTP 429 Too Many Requests", "id": "LOG-2"}
- `CHG-1` {"component": "orders_api", "type": "dependency", "time": "2026-12-07T08:00:00", "summary": "Polling interval 60s to 1s", "id": "CHG-1"}

## Missing evidence
- No metric anomaly recorded at the suspected component

## Recommendation (remediation)
Reduce the load or add backoff for the dependency used by orders_api; agree limits with the dependency owner (see CHG-1: Polling interval 60s to 1s).

**Impact:** 4 downstream component(s) are fed by orders_api; the alert is on revenue_dashboard
Affected: daily_revenue_table, orders_ingest, revenue_dashboard, transform_job

### Risks
- Slower polling delays data
- Backoff can mask a real outage

### Validation approach
- Check the dependency's rate-limit headers
- Run a controlled test at the new rate
- Confirm no further 429/5xx responses over a cycle

### Rollback
- Restore the previous polling interval
- Disable the new retry policy
- Restore the state recorded before CHG-1 if the fix makes things worse

Suggested owner: Integration owner | Effort: 30-90 min

Package fingerprint (SHA-256): `68c06748807b4ba855dcc630c60af43eb22ea981c17e3a2fa104c4671900d3df`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
