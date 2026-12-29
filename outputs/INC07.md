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

## Timeline (oldest first)
| Time | Component | Record | What it shows |
|---|---|---|---|
| 2026-12-07 08:00:00 | orders_api | `CHG-1` | change (dependency): Polling interval 60s to 1s |
| 2026-12-07 08:40:00 | orders_api | `LOG-2` | ERROR HTTP 429 Too Many Requests |
| 2026-12-07 08:55:00 | revenue_dashboard | `MET-1` | metric rows_loaded_pct = 10 (normal 100) |
| 2026-12-07 09:00:00 | revenue_dashboard | `LOG-1` | ERROR Data is stale |
| 2026-12-07 09:00:00 | revenue_dashboard | ALERT | Revenue dashboard freshness/volume alert |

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

Package fingerprint (SHA-256): `699148d65b3b3354b5e38993aded760b59d4f635884986b8576dc9bf0023ef96`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
