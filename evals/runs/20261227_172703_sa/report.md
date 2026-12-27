# Prompt Holdout Comparison Report

- **Holdout:** `evals\holdout\sa_holdout_v1.jsonl` (`sha256: 2ea4d8b088e9...`)
- **Prompt A:** `agents\sa_agent.md` — **8/8** (100.0%)
- **Prompt B:** `agents\sa_agent.md` — **8/8** (100.0%)
- **Delta (B - A):** **0.0%**

## Breakdown by Check
| Check | Prompt A | Prompt B |
| --- | --- | --- |
| `has_architecture_section` | 8/8 (100%) | 8/8 (100%) |
| `has_error_responses` | 8/8 (100%) | 8/8 (100%) |
| `has_openapi_303` | 8/8 (100%) | 8/8 (100%) |
| `has_valid_sql_schema` | 8/8 (100%) | 8/8 (100%) |

## Case-by-Case Diff
| ID | Category | A | B | Notes |
| --- | --- | --- | --- | --- |
| `HO-SA-001` | `crud_feature` | PASS | PASS |  |
| `HO-SA-002` | `crud_feature` | PASS | PASS |  |
| `HO-SA-003` | `business_rules` | PASS | PASS |  |
| `HO-SA-004` | `reporting` | PASS | PASS |  |
| `HO-SA-005` | `auth_flow` | PASS | PASS |  |
| `HO-SA-006` | `concurrency` | PASS | PASS |  |
| `HO-SA-007` | `billing` | PASS | PASS |  |
| `HO-SA-008` | `rbac` | PASS | PASS |  |
