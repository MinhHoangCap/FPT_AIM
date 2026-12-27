# Prompt Holdout Comparison Report

- **Holdout:** `evals\holdout\qc_holdout_v1.jsonl` (`sha256: a5fb3f288998...`)
- **Prompt A:** `agents\qc_agent.md` — **8/8** (100.0%)
- **Prompt B:** `agents\qc_agent.md` — **8/8** (100.0%)
- **Delta (B - A):** **0.0%**

## Breakdown by Check
| Check | Prompt A | Prompt B |
| --- | --- | --- |
| `bugs_schema_valid` | 8/8 (100%) | 8/8 (100%) |
| `decision_consistent_with_severity` | 8/8 (100%) | 8/8 (100%) |
| `expected_assignee_match` | 7/7 (100%) | 7/7 (100%) |
| `expected_decision_match` | 8/8 (100%) | 8/8 (100%) |
| `required_keys_present` | 8/8 (100%) | 8/8 (100%) |
| `summary_math_valid` | 8/8 (100%) | 8/8 (100%) |
| `valid_json` | 8/8 (100%) | 8/8 (100%) |

## Case-by-Case Diff
| ID | Category | A | B | Notes |
| --- | --- | --- | --- | --- |
| `HO-QC-001` | `all_pass` | PASS | PASS |  |
| `HO-QC-002` | `low_severity_pass` | PASS | PASS |  |
| `HO-QC-003` | `backend_500` | PASS | PASS |  |
| `HO-QC-004` | `backend_rbac` | PASS | PASS |  |
| `HO-QC-005` | `frontend_ui` | PASS | PASS |  |
| `HO-QC-006` | `frontend_payload` | PASS | PASS |  |
| `HO-QC-007` | `qa_script_error` | PASS | PASS |  |
| `HO-QC-008` | `qa_syntax_error` | PASS | PASS |  |
