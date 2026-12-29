---
name: prompt-ab-evaluation
description: >-
  Compare two prompt versions for any of the 8 SDLC agents against a frozen
  SHA-256-verified holdout dataset using deterministic validators. Use when
  evaluating prompt edits in agents/, running A/B prompt comparisons, or
  verifying the evaluation pipeline in dry-run mode.
---

# Prompt A/B Evaluation

## Prerequisites & Scope
- Supported `--agent` values: `ba`, `sa`, `dev_be`, `dev_fe`, `security`, `qa`, `qc`, `orchestrator`.
- Holdout files live at `evals/holdout/<agent>_holdout_v1.jsonl` with integrity locks at `evals/holdout/<agent>_holdout_v1.sha256`.
- **Never** copy holdout cases into agent prompt few-shot examples, and **never** edit `.jsonl` holdout files without intentionally versioning and updating `.sha256`.

## Instructions

1. **Verify pipeline without API key (`--dry-run`)**:
   ```powershell
   python evals/compare_prompts.py --agent <agent> --prompt-a agents/<agent>_agent.md --prompt-b agents/<agent>_agent.md --dry-run
   ```
   *(Note: for orchestrator, the prompt file is `agents/orchestrator.md`.)*

2. **Run live A/B comparison via OpenAI-compatible API**:
   Set `$env:LLM_API_KEY` (and optionally `$env:LLM_BASE_URL`, defaults to `https://api.openai.com/v1`), then run:
   ```powershell
   python evals/compare_prompts.py --agent <agent> --prompt-a <path_a> --prompt-b <path_b> --model gpt-4o-mini --temperature 0
   ```

3. **Score pre-generated outputs offline (no API call)**:
   ```powershell
   python evals/compare_prompts.py --agent <agent> --prompt-a <path_a> --prompt-b <path_b> --outputs-a <dir_a> --outputs-b <dir_b>
   ```

4. **Review results**:
   - Inspect `evals/runs/<timestamp>_<agent>/report.md` and `summary.json`.
   - Confirm SHA-256 verification passed and compare pass rates and per-case validator errors between `prompt_a` and `prompt_b`.
