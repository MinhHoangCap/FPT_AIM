---
name: holdout-suite-curation
description: >-
  Curate or version frozen holdout evaluation datasets (.jsonl) and their
  SHA-256 checksum locks in evals/holdout/. Use when adding new evaluation
  cases for SDLC agents or intentionally creating a new holdout version.
---

# Holdout Suite Curation

## Rules
- Keep `*_holdout_v1.jsonl` frozen unless intentionally creating a new version (e.g., `*_holdout_v2.jsonl`). `evals/compare_prompts.py` aborts if a `.jsonl` file mismatches its `.sha256` checksum.
- **No data leakage**: Never duplicate holdout cases into few-shot examples in `agents/*.md`.

## Instructions

1. **Inspect existing format** in `evals/holdout/<agent>_holdout_v1.jsonl`:
   Each line is a JSON object with `id`, `input`, and `expected` fields matching the checks in `evals/ba_validator.py` or `evals/agent_validators.py`.

2. **Create or update the versioned `.jsonl` file** ensuring every line is valid JSON and covers happy paths, edge cases, and constraint-violation traps.

3. **Generate/update the SHA-256 checksum file**:
   ```powershell
   (Get-FileHash evals/holdout/<agent>_holdout_v2.jsonl -Algorithm SHA256).Hash.ToLower() | Out-File -Encoding ascii evals/holdout/<agent>_holdout_v2.sha256
   ```

4. **Verify integrity and validator compatibility**:
   Run `compare_prompts.py --dry-run` against the new holdout file (passing `--holdout` if supported, or confirming `verify_holdout_checksum` passes without mismatch).
