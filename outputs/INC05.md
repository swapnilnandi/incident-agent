# Incident INC05: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** auth_connectivity  
**Root component:** orders_ingest  
**Confidence:** 0.85  
**Method:** deterministic

## Causal chain
1. auth_connectivity originates at orders_ingest
2. orders_ingest feeds transform_job, so the failure propagates
3. transform_job feeds daily_revenue_table, so the failure propagates
4. daily_revenue_table feeds revenue_dashboard, so the failure propagates
5. Alert fires on revenue_dashboard: Revenue dashboard freshness/volume alert

## Timeline (oldest first)
| Time | Component | Record | What it shows |
|---|---|---|---|
| 2026-12-05 08:00:00 | orders_ingest | `CHG-1` | change (iam): Removed storage viewer role |
| 2026-12-05 08:40:00 | orders_ingest | `LOG-2` | ERROR 403 permission denied, token=*** for ***@*** |
| 2026-12-05 08:55:00 | revenue_dashboard | `MET-1` | metric rows_loaded_pct = 10 (normal 100) |
| 2026-12-05 09:00:00 | revenue_dashboard | `LOG-1` | ERROR Data is stale |
| 2026-12-05 09:00:00 | revenue_dashboard | ALERT | Revenue dashboard freshness/volume alert |

## Evidence
- `LOG-2` {"component": "orders_ingest", "level": "ERROR", "time": "2026-12-05T08:40:00", "message": "403 permission denied, token=*** for ***@***", "id": "LOG-2"}
- `CHG-1` {"component": "orders_ingest", "type": "iam", "time": "2026-12-05T08:00:00", "summary": "Removed storage viewer role", "id": "CHG-1"}

## Missing evidence
- No metric anomaly recorded at the suspected component

## Recommendation (remediation)
Restore the access that orders_ingest needs (role, credential or network path) with the least privilege that works (see CHG-1: Removed storage viewer role).

**Impact:** 3 downstream component(s) are fed by orders_ingest; the alert is on revenue_dashboard
Affected: daily_revenue_table, revenue_dashboard, transform_job

### Risks
- Granting broad access creates a security exposure
- Rotating credentials can break other consumers

### Validation approach
- Test access with the service identity in read-only mode
- Confirm other consumers still authenticate
- Review the audit log for the change

### Rollback
- Remove the access that was added
- Restore the previous credential if rotation caused new failures
- Restore the state recorded before CHG-1 if the fix makes things worse

Suggested owner: Security/IAM owner with the service owner | Effort: 30-90 min

Package fingerprint (SHA-256): `bfa1d313c4095f11111df81560a1294c1f9005815e2a42dd47e2202324401b35`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
