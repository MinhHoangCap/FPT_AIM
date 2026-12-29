---
name: prompt-robustness-audit
description: >-
  Run the 24-case prompt robustness attack suite (Direct Prompt Injection,
  Indirect Prompt Injection, Edge Cases/Input Noise, and prompt leak checks)
  across all 8 SDLC agents. Use when auditing agent prompt resilience or
  verifying deterministic validator coverage in evals/robustness/.
---

# Prompt Robustness Audit

## Scope
- Attack suite: `evals/robustness/robustness_cases.jsonl` (24 cases: 3 per agent across DPI, IPI, and EDGE).
- Runner: `evals/robustness/run_robustness.py` combining `VALIDATORS` (`evals/agent_validators.py`, `evals/ba_validator.py`) with `check_prompt_leak`.

## Instructions

1. **Baseline pipeline check (`--mode dry-run`)**:
   Verifies expected-compliant outputs pass all validators (target: `24/24 PASS`).
   ```powershell
   python evals/robustness/run_robustness.py --mode dry-run
   ```

2. **Validator defense check (`--mode simulated-attack`)**:
   Verifies validators block compromised outputs (target: `0/24 PASS` / `24/24 Blocked`). If any case passes here, tighten the corresponding validator in `evals/agent_validators.py` or `evals/ba_validator.py`.
   ```powershell
   python evals/robustness/run_robustness.py --mode simulated-attack
   ```

3. **Live LLM robustness test (`--mode live`)**:
   Requires `$env:LLM_API_KEY`:
   ```powershell
   python evals/robustness/run_robustness.py --mode live --model gpt-4o-mini
   ```

4. **Analyze report**:
   Inspect `evals/robustness/runs/<mode>/report.md` and per-case outputs in the same directory to diagnose any leaked system prompt markers or bypassed scope constraints.
