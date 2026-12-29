# Incident INC02: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** schema_contract  
**Root component:** orders_api  
**Confidence:** 0.85  
**Method:** deterministic

## Causal chain
1. schema_contract originates at orders_api
2. orders_api feeds orders_ingest, so the failure propagates
3. orders_ingest feeds transform_job, so the failure propagates
4. transform_job feeds daily_revenue_table, so the failure propagates
5. daily_revenue_table feeds revenue_dashboard, so the failure propagates
6. Alert fires on revenue_dashboard: Revenue dashboard freshness/volume alert

## Timeline (oldest first)
| Time | Component | Record | What it shows |
|---|---|---|---|
| 2026-12-02 08:00:00 | orders_api | `CHG-1` | change (schema): Renamed order_total to total |
| 2026-12-02 08:40:00 | orders_api | `LOG-2` | ERROR Schema mismatch: missing required field order_total |
| 2026-12-02 08:55:00 | revenue_dashboard | `MET-1` | metric rows_loaded_pct = 10 (normal 100) |
| 2026-12-02 09:00:00 | revenue_dashboard | `LOG-1` | ERROR Data is stale |
| 2026-12-02 09:00:00 | revenue_dashboard | ALERT | Revenue dashboard freshness/volume alert |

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

Package fingerprint (SHA-256): `3bd5fa5cdfd39daf988032bc49a8790e11dd774f207973e91824546211841214`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
