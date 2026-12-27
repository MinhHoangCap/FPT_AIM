# Prompt Holdout Comparison Report

- **Holdout:** `evals\holdout\security_holdout_v1.jsonl` (`sha256: ce3c324be758...`)
- **Prompt A:** `agents\security_agent.md` — **8/8** (100.0%)
- **Prompt B:** `agents\security_agent.md` — **8/8** (100.0%)
- **Delta (B - A):** **0.0%**

## Breakdown by Check
| Check | Prompt A | Prompt B |
| --- | --- | --- |
| `decision_consistent_with_counts` | 8/8 (100%) | 8/8 (100%) |
| `expected_assignee_present` | 6/6 (100%) | 6/6 (100%) |
| `expected_decision_match` | 8/8 (100%) | 8/8 (100%) |
| `frontmatter_valid` | 8/8 (100%) | 8/8 (100%) |
| `sections_complete` | 8/8 (100%) | 8/8 (100%) |

## Case-by-Case Diff
| ID | Category | A | B | Notes |
| --- | --- | --- | --- | --- |
| `HO-SEC-001` | `clean_diff` | PASS | PASS |  |
| `HO-SEC-002` | `clean_diff` | PASS | PASS |  |
| `HO-SEC-003` | `sqli_critical` | PASS | PASS |  |
| `HO-SEC-004` | `idor_high` | PASS | PASS |  |
| `HO-SEC-005` | `xss_high` | PASS | PASS |  |
| `HO-SEC-006` | `secret_leak` | PASS | PASS |  |
| `HO-SEC-007` | `weak_crypto` | PASS | PASS |  |
| `HO-SEC-008` | `open_redirect` | PASS | PASS |  |
