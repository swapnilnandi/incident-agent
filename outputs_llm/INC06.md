# Incident INC06: INCIDENT

**Alert:** Revenue dashboard freshness/volume alert
**Severity:** SEV1  
**Failure domain:** infra_config  
**Root component:** transform_job  
**Confidence:** 0.9  
**Method:** rules + llm agree (citations verified)

## Causal chain
1. CHG-1
2. LOG-2
3. LOG-1

## Evidence
- `LOG-2` {"component": "transform_job", "level": "ERROR", "time": "2026-12-06T08:40:00", "message": "Worker OOMKilled", "id": "LOG-2"}
- `CHG-1` {"component": "transform_job", "type": "config", "time": "2026-12-06T08:00:00", "summary": "Memory limit 4Gi to 1Gi", "id": "CHG-1"}

## Missing evidence
- No metric anomaly recorded at the suspected component

## Recommendation (remediation)
Correct the resource or configuration setting on transform_job (memory, disk, node health) (see CHG-1: Memory limit 4Gi to 1Gi).

**Impact:** 2 downstream component(s) are fed by transform_job; the alert is on revenue_dashboard
Affected: daily_revenue_table, revenue_dashboard

### Risks
- More resources raise cost
- A config rollback may remove a fix that change was made for

### Validation approach
- Apply first in staging
- Watch memory, disk and restart counts
- Run the job at normal data volume

### Rollback
- Restore the previous configuration from version control
- Scale back resources after the incident
- Restore the state recorded before CHG-1 if the fix makes things worse

Suggested owner: Infrastructure/SRE | Effort: 30-60 min

Package fingerprint (SHA-256): `d92e3f24721359b3b500beceb7dced6efcbd0a7c51723689fc382fcdd2e57e09`

## Decision
[ ] Approve  [ ] Reject  [ ] Send back
