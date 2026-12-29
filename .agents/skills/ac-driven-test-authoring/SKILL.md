---
name: ac-driven-test-authoring
description: >-
  Create 04_test_plan.md and automated API/E2E tests in workspace/tests/ mapped
  to Acceptance Criteria (ac_ref) from 01_prd.md and 02_openapi.yaml. Use when
  executing QA test authoring independently of DEV implementation.
disable-model-invocation: true
---

# AC-Driven Test Authoring

## Scope & Constraints
- Derive tests strictly from `01_prd.md` and `02_openapi.yaml` (black-box, independent of DEV code).
- Only write to `artifacts/<feature_id>/04_test_plan.md` and `workspace/tests/`. Never modify `workspace/backend/` or `workspace/frontend/`.
- Every test case in `04_test_plan.md` and every test function in `workspace/tests/` **must** include its `ac_ref` (e.g., `"""ac_ref: AC-01.1"""`).
- Assert HTTP status codes, JSON response structure, and `errorCode` for Happy, Edge, and Error cases.

## Required Outputs
1. `artifacts/<feature_id>/04_test_plan.md` with table:
   `| TC_ID | AC_Ref | Loại (Happy/Edge/Error) | Mô tả | Dữ liệu đầu vào | Kết quả mong đợi |`
2. Runnable automated test files in `workspace/tests/`.
