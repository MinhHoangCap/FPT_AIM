---
name: qc-execution-triage
description: >-
  Execute automated tests in workspace/tests/ via runner, extract real
  evidence_log from stdout/stderr, classify severity, and assign bugs to
  DEV_BE, DEV_FE, or QA in 05_bug_report.json. Use at the SDLC QC gate.
disable-model-invocation: true
---

# QC Execution & Bug Triage

## Scope & Constraints
- **Never** modify product source code or test scripts.
- All `PASS`/`FAIL` conclusions and `evidence_log` entries must be extracted directly from real `runner` output—never fabricated.
- Assignment rules (`assigned_to`):
  - `DEV_BE`: HTTP 5xx, business logic errors, JSON contract mismatch, DB errors.
  - `DEV_FE`: UI rendering errors, wrong API payload/call, unhandled error states.
  - `QA`: Syntax errors in test scripts or assertions contradicting `02_openapi.yaml`.
- Set `decision: "PASS"` **only** when there are zero `CRITICAL` or `HIGH` bugs.

## Required Output (`artifacts/<feature_id>/05_bug_report.json`)
```json
{
  "feature_id": "FEAT-XXX",
  "run_id": "run-YYYYMMDD-01",
  "decision": "PASS | FAIL",
  "summary": { "total_tests": 0, "passed": 0, "failed": 0 },
  "bugs": [
    {
      "bug_id": "BUG-001",
      "severity": "CRITICAL | HIGH | MEDIUM | LOW",
      "assigned_to": "DEV_BE | DEV_FE | QA",
      "ac_ref": "AC-01.2",
      "title": "Short bug title",
      "steps_to_reproduce": ["Step 1"],
      "expected": "Expected result",
      "actual": "Actual result",
      "evidence_log": "Exact stdout/stderr snippet from runner"
    }
  ]
}
```
