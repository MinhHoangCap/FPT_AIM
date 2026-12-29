---
name: scoped-bug-remediation
description: >-
  Fix specific bugs or security findings assigned to DEV_BE, DEV_FE, or QA from
  03_security_review.md or 05_bug_report.json within strict directory scope and
  verify with runner. Use during SDLC retry loops when Security or QC fails.
disable-model-invocation: true
---

# Scoped Bug Remediation

## Scope & Constraints
- Filter findings/bugs strictly by `assigned_to` matching your role (`DEV_BE`, `DEV_FE`, or `QA`).
- Only edit files within your permitted directory:
  - `DEV_BE` -> `workspace/backend/`
  - `DEV_FE` -> `workspace/frontend/`
  - `QA` -> `workspace/tests/`
- Do not refactor unrelated working code.
- Re-run build/tests via `runner` after applying fixes.

## Output Requirements
- **For `DEV_BE` / `DEV_FE`**: Output the standard JSON handoff with `fixed_bug_ids` listing every resolved `BUG-XXX` or `SEC-XXX` ID and `build_check: "PASS"`.
- **For `QA`**: Update the test script in `workspace/tests/` so assertions match `02_openapi.yaml` and preserve the `ac_ref` tag.
