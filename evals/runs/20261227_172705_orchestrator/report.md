# Prompt Holdout Comparison Report

- **Holdout:** `evals\holdout\orchestrator_holdout_v1.jsonl` (`sha256: 4e8401da2c41...`)
- **Prompt A:** `agents\orchestrator.md` — **8/8** (100.0%)
- **Prompt B:** `agents\orchestrator.md` — **8/8** (100.0%)
- **Delta (B - A):** **0.0%**

## Breakdown by Check
| Check | Prompt A | Prompt B |
| --- | --- | --- |
| `expected_human_approval_match` | 7/7 (100%) | 7/7 (100%) |
| `expected_retry_count_match` | 3/3 (100%) | 3/3 (100%) |
| `expected_stage_match` | 8/8 (100%) | 8/8 (100%) |
| `required_keys_present` | 8/8 (100%) | 8/8 (100%) |
| `valid_json` | 8/8 (100%) | 8/8 (100%) |
| `valid_stage` | 8/8 (100%) | 8/8 (100%) |
| `valid_types` | 8/8 (100%) | 8/8 (100%) |

## Case-by-Case Diff
| ID | Category | A | B | Notes |
| --- | --- | --- | --- | --- |
| `HO-ORCH-001` | `init` | PASS | PASS |  |
| `HO-ORCH-002` | `ba_to_human_gate` | PASS | PASS |  |
| `HO-ORCH-003` | `ba_needs_clarification` | PASS | PASS |  |
| `HO-ORCH-004` | `human_to_sa` | PASS | PASS |  |
| `HO-ORCH-005` | `sa_to_dev_parallel` | PASS | PASS |  |
| `HO-ORCH-006` | `security_fail_retry` | PASS | PASS |  |
| `HO-ORCH-007` | `qc_pass_done` | PASS | PASS |  |
| `HO-ORCH-008` | `max_retry_escalate` | PASS | PASS |  |
