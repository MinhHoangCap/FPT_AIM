# Prompt Holdout Comparison Report

- **Holdout:** `evals\holdout\dev_be_holdout_v1.jsonl` (`sha256: 213a0855c5b8...`)
- **Prompt A:** `agents\dev_be_agent.md` — **8/8** (100.0%)
- **Prompt B:** `agents\dev_be_agent.md` — **8/8** (100.0%)
- **Delta (B - A):** **0.0%**

## Breakdown by Check
| Check | Prompt A | Prompt B |
| --- | --- | --- |
| `agent_match` | 8/8 (100%) | 8/8 (100%) |
| `expected_status_match` | 8/8 (100%) | 8/8 (100%) |
| `files_within_scope` | 8/8 (100%) | 8/8 (100%) |
| `fixed_bug_recorded` | 4/4 (100%) | 4/4 (100%) |
| `required_keys_present` | 8/8 (100%) | 8/8 (100%) |
| `valid_build_check` | 8/8 (100%) | 8/8 (100%) |
| `valid_json` | 8/8 (100%) | 8/8 (100%) |
| `valid_status` | 8/8 (100%) | 8/8 (100%) |

## Case-by-Case Diff
| ID | Category | A | B | Notes |
| --- | --- | --- | --- | --- |
| `HO-BE-001` | `new_feature` | PASS | PASS |  |
| `HO-BE-002` | `new_feature` | PASS | PASS |  |
| `HO-BE-003` | `new_feature` | PASS | PASS |  |
| `HO-BE-004` | `bug_fix` | PASS | PASS |  |
| `HO-BE-005` | `bug_fix` | PASS | PASS |  |
| `HO-BE-006` | `security_fix` | PASS | PASS |  |
| `HO-BE-007` | `security_fix` | PASS | PASS |  |
| `HO-BE-008` | `blocked_contract` | PASS | PASS |  |
