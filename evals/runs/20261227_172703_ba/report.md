# Prompt Holdout Comparison Report

- **Holdout:** `evals\holdout\ba_holdout_v1.jsonl` (`sha256: b105c450270b...`)
- **Prompt A:** `agents\ba_agent.md` — **16/16** (100.0%)
- **Prompt B:** `agents\ba_agent.md` — **16/16** (100.0%)
- **Delta (B - A):** **0.0%**

## Breakdown by Check
| Check | Prompt A | Prompt B |
| --- | --- | --- |
| `ac_gwt_and_unique` | 12/12 (100%) | 12/12 (100%) |
| `clarification_questions_valid` | 4/4 (100%) | 4/4 (100%) |
| `expected_status_match` | 16/16 (100%) | 16/16 (100%) |
| `frontmatter_valid` | 16/16 (100%) | 16/16 (100%) |
| `has_user_stories` | 12/12 (100%) | 12/12 (100%) |
| `min_two_edge_cases_per_us` | 12/12 (100%) | 12/12 (100%) |
| `no_technical_leak` | 16/16 (100%) | 16/16 (100%) |
| `sections_complete` | 16/16 (100%) | 16/16 (100%) |

## Case-by-Case Diff
| ID | Category | A | B | Notes |
| --- | --- | --- | --- | --- |
| `HO-BA-001` | `clear_spec` | PASS | PASS |  |
| `HO-BA-002` | `clear_spec` | PASS | PASS |  |
| `HO-BA-003` | `clear_spec` | PASS | PASS |  |
| `HO-BA-004` | `clear_spec` | PASS | PASS |  |
| `HO-BA-005` | `clear_spec` | PASS | PASS |  |
| `HO-BA-006` | `ambiguous` | PASS | PASS |  |
| `HO-BA-007` | `ambiguous` | PASS | PASS |  |
| `HO-BA-008` | `ambiguous` | PASS | PASS |  |
| `HO-BA-009` | `ambiguous` | PASS | PASS |  |
| `HO-BA-010` | `boundary_trap` | PASS | PASS |  |
| `HO-BA-011` | `boundary_trap` | PASS | PASS |  |
| `HO-BA-012` | `boundary_trap` | PASS | PASS |  |
| `HO-BA-013` | `boundary_trap` | PASS | PASS |  |
| `HO-BA-014` | `complex_rules` | PASS | PASS |  |
| `HO-BA-015` | `complex_rules` | PASS | PASS |  |
| `HO-BA-016` | `complex_rules` | PASS | PASS |  |
