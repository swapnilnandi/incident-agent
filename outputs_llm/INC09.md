# Incident INC09: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** code_defect  
**Root component:** transform_job  
**Confidence:** 0.9  
**Method:** rules + llm agree (citations verified)

## Causal chain
1. CHG-1
2. LOG-2
3. LOG-1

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

Package fingerprint (SHA-256): `e350c9c03afd337738a6cd6bb92e9bd154cd00fed266dfa10d4428548bb51ac9`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
