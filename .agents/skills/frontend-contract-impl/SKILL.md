---
name: frontend-contract-impl
description: >-
  Implement frontend UI components, state management, and API clients inside
  workspace/frontend/ strictly matching 01_prd.md and 02_openapi.yaml. Use when
  executing DEV_FE tasks in the SDLC pipeline.
disable-model-invocation: true
---

# Frontend Contract Implementation

## Scope & Constraints
- Strictly match request/response schemas in `02_openapi.yaml`; never invent undocumented fields. If `02_openapi.yaml` lacks required schemas (e.g., `ErrorResponse`), stop and report `status: "BLOCKED"`.
- Only create or edit files inside `workspace/frontend/`.
- Handle all UI states: `loading`, `success`, `empty`, and error messages mapped to API `errorCode`.
- Remove all hardcoded mock data before handoff; all actions must call the API client.
- Run build/type-check via `runner` with zero syntax/type errors before handoff.

## Required Handoff Output (JSON)
```json
{
  "agent": "DEV_FE",
  "status": "READY | BLOCKED",
  "changed_files": ["workspace/frontend/..."],
  "build_check": "PASS | FAIL",
  "fixed_bug_ids": [],
  "notes": "Brief summary or blocker details"
}
```
