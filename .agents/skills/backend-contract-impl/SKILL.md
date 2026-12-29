---
name: backend-contract-impl
description: >-
  Implement backend API routes, business services, data repositories, and unit
  tests inside workspace/backend/ strictly following 02_openapi.yaml and
  02_schema.sql. Use when executing DEV_BE tasks in the SDLC pipeline.
disable-model-invocation: true
---

# Backend Contract Implementation

## Scope & Constraints
- `02_openapi.yaml` is the **Single Source of Truth**: never alter endpoints, HTTP methods, status codes, or JSON field names. If a contract/schema conflict is found, stop and report `status: "BLOCKED"`.
- Only create or edit files inside `workspace/backend/`. Never touch `workspace/frontend/`, `workspace/tests/`, or `artifacts/`.
- Implement input validation and exception handling returning the exact `ErrorResponse` (`errorCode`) defined in `02_openapi.yaml`.
- Run build/compile and unit tests via `runner` before handoff.

## Required Handoff Output (JSON)
```json
{
  "agent": "DEV_BE",
  "status": "READY | BLOCKED",
  "changed_files": ["workspace/backend/..."],
  "build_check": "PASS | FAIL",
  "fixed_bug_ids": [],
  "notes": "Brief summary or blocker details"
}
```
