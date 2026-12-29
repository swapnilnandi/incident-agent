# Incident INC09: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** code_defect  
**Root component:** transform_job  
**Confidence:** 0.85  
**Method:** deterministic

## Causal chain
1. code_defect originates at transform_job
2. transform_job feeds daily_revenue_table, so the failure propagates
3. daily_revenue_table feeds revenue_dashboard, so the failure propagates
4. Alert fires on revenue_dashboard: Revenue dashboard freshness/volume alert

## Timeline (oldest first)
| Time | Component | Record | What it shows |
|---|---|---|---|
| 2026-12-09 08:00:00 | transform_job | `CHG-1` | change (code): Refactored currency parser |
| 2026-12-09 08:40:00 | transform_job | `LOG-2` | ERROR Traceback: KeyError 'currency' |
| 2026-12-09 08:55:00 | revenue_dashboard | `MET-1` | metric rows_loaded_pct = 10 (normal 100) |
| 2026-12-09 09:00:00 | revenue_dashboard | `LOG-1` | ERROR Data is stale |
| 2026-12-09 09:00:00 | revenue_dashboard | ALERT | Revenue dashboard freshness/volume alert |

## Evidence
- `LOG-2` {"component": "transform_job", "level": "ERROR", "time": "2026-12-09T08:40:00", "message": "Traceback: KeyError 'currency'", "id": "LOG-2"}
- `CHG-1` {"component": "transform_job", "type": "code", "time": "2026-12-09T08:00:00", "summary": "Refactored currency parser", "id": "CHG-1"}

## Missing evidence
- No metric anomaly recorded at the suspected component

## Recommendation (remediation)
Fix or revert the defective code in transform_job; add a regression test for the failing input (see CHG-1: Refactored currency parser).

**Impact:** 2 downstream component(s) are fed by transform_job; the alert is on revenue_dashboard
Affected: daily_revenue_table, revenue_dashboard

### Risks
- A hotfix has had less review
- Reverting can remove other changes released with it

### Validation approach
- Reproduce the failure in a test
- Run the full test suite
- Deploy to staging and replay the failing input

### Rollback
- Redeploy the previous release
- Feature-flag the change off if available
- Restore the state recorded before CHG-1 if the fix makes things worse

Suggested owner: Service code owner | Effort: 1-4 hours

Package fingerprint (SHA-256): `abbe14291d743579c77f5d4d1c96cf5a91f2450d23d26a6d65c507123fa8afdc`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
