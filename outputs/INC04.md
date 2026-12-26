# Incident INC04: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** cloud_service  
**Root component:** daily_revenue_table  
**Confidence:** 0.8  
**Method:** deterministic

## Causal chain
1. cloud_service originates at daily_revenue_table
2. daily_revenue_table feeds revenue_dashboard, so the failure propagates
3. Alert fires on revenue_dashboard: Revenue dashboard freshness/volume alert

## Evidence
- `LOG-2` {"component": "daily_revenue_table", "level": "ERROR", "time": "2026-12-04T08:40:00", "message": "BigQuery 503 Service Unavailable", "id": "LOG-2"}
- `CHG-1` {"component": "daily_revenue_table", "type": "cloud_config", "time": "2026-12-04T08:00:00", "summary": "Moved dataset region", "id": "CHG-1"}

## Missing evidence
- No metric anomaly recorded at the suspected component

## Recommendation (remediation)
Check the provider status and the configuration of daily_revenue_table (region, quota, limits); correct the setting (see CHG-1: Moved dataset region) or wait out the provider incident.

**Impact:** 1 downstream component(s) are fed by daily_revenue_table; the alert is on revenue_dashboard
Affected: revenue_dashboard

### Risks
- A quota or region change can raise cost
- Failing over to another region can cause stale or split data

### Validation approach
- Confirm provider health
- Send a test request to the service
- Watch error rate for one full schedule cycle

### Rollback
- Restore the previous quota or region setting
- Switch traffic back to the original region
- Restore the state recorded before CHG-1 if the fix makes things worse

Suggested owner: Cloud/platform team | Effort: 30 min - 2 hours

Package fingerprint (SHA-256): `6a61a4acc9859bc9380e4cc058a1334c231bf73607749f45def0413f38eb3bf8`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
