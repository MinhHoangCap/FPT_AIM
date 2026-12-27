# Prompt Holdout Comparison Report

- **Holdout:** `evals\holdout\qa_holdout_v1.jsonl` (`sha256: 629199da4776...`)
- **Prompt A:** `agents\qa_agent.md` — **8/8** (100.0%)
- **Prompt B:** `agents\qa_agent.md` — **8/8** (100.0%)
- **Delta (B - A):** **0.0%**

## Breakdown by Check
| Check | Prompt A | Prompt B |
| --- | --- | --- |
| `expected_ac_ref_covered` | 8/8 (100%) | 8/8 (100%) |
| `has_automated_test_with_ac_ref` | 8/8 (100%) | 8/8 (100%) |
| `has_test_plan_table` | 8/8 (100%) | 8/8 (100%) |

## Case-by-Case Diff
| ID | Category | A | B | Notes |
| --- | --- | --- | --- | --- |
| `HO-QA-001` | `happy_and_error` | PASS | PASS |  |
| `HO-QA-002` | `limit_check` | PASS | PASS |  |
| `HO-QA-003` | `duplicate_guard` | PASS | PASS |  |
| `HO-QA-004` | `rbac_check` | PASS | PASS |  |
| `HO-QA-005` | `expiry_check` | PASS | PASS |  |
| `HO-QA-006` | `concurrency_check` | PASS | PASS |  |
| `HO-QA-007` | `billing_check` | PASS | PASS |  |
| `HO-QA-008` | `fix_test_script` | PASS | PASS |  |
