# Incident INC02: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** schema_contract  
**Root component:** orders_api  
**Confidence:** 0.9  
**Method:** rules + llm agree (citations verified)

## Causal chain
1. CHG-1
2. LOG-2
3. LOG-1

## Evidence
- `LOG-2` {"component": "orders_api", "level": "ERROR", "time": "2026-12-02T08:40:00", "message": "Schema mismatch: missing required field order_total", "id": "LOG-2"}
- `CHG-1` {"component": "orders_api", "type": "schema", "time": "2026-12-02T08:00:00", "summary": "Renamed order_total to total", "id": "CHG-1"}

## Missing evidence
- No metric anomaly recorded at the suspected component

## Recommendation (remediation)
Restore a compatible schema at orders_api, or update the consumers to the new contract (see CHG-1: Renamed order_total to total).

**Impact:** 4 downstream component(s) are fed by orders_api; the alert is on revenue_dashboard
Affected: daily_revenue_table, orders_ingest, revenue_dashboard, transform_job

### Risks
- Reverting a schema change can break systems that already use the new shape
- Updating consumers needs coordinated deploys

### Validation approach
- Diff producer and consumer schemas
- Run contract tests on a sample
- Confirm downstream tables load without column errors

### Rollback
- Re-apply the previous schema version
- Keep the old version available until consumers are confirmed
- Restore the state recorded before CHG-1 if the fix makes things worse

Suggested owner: Producer and consumer team leads | Effort: 1-4 hours

Package fingerprint (SHA-256): `c5e2d08a624cec62c115ef3f8cb8dfb16d4b7b6f39c820c37ec08816917a68df`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
