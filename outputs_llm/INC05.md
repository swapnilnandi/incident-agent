# Incident INC05: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** auth_connectivity  
**Root component:** orders_ingest  
**Confidence:** 0.9  
**Method:** rules + llm agree (citations verified)

## Causal chain
1. CHG-1
2. LOG-2
3. LOG-1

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

Package fingerprint (SHA-256): `6eef2b06b780b3e679d30ed4dd8922d008d104d9f10ae7fa5d9c063b59a38a68`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
