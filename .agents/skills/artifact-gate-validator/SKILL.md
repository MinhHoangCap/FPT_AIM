---
name: artifact-gate-validator
description: >-
  Run deterministic schema, frontmatter, scope, and contract checks on SDLC
  agent outputs using evals/ba_validator.py and evals/agent_validators.py.
  Use before advancing any SDLC stage or when verifying artifact compliance.
disable-model-invocation: true
---

# Artifact Gate Validator

## Validator Mapping
All 8 agent validators are registered in `VALIDATORS` inside `evals/agent_validators.py`:
- `ba` (`evals/ba_validator.py` -> `validate_ba_output`): YAML frontmatter, 4 required sections, `Given-When-Then` ACs, >= 2 edge cases/US, no SQL/API/code blocks.
- `sa` (`validate_sa_output`): Architecture section, SQL `CREATE TABLE` + `PRIMARY KEY`, OpenAPI `3.0.3` with `paths:` and `responses:`.
- `dev_be` / `dev_fe` (`validate_dev_be_output`, `validate_dev_fe_output`): Required handoff JSON keys, `changed_files` strictly under `workspace/backend/` or `workspace/frontend/`.
- `security` (`validate_security_output`): Frontmatter (`decision`, `critical_count`, `high_count`), `FAIL` if `critical_count + high_count > 0`.
- `qa` (`validate_qa_output`): Test plan table + `ac_ref` tags in test code.
- `qc` (`validate_qc_output`): Valid bug report JSON, non-empty `evidence_log`, `FAIL` if any `CRITICAL`/`HIGH` bug exists.
- `orchestrator` (`validate_orchestrator_output`): Valid `00_state.json` keys, stage enum, and types.

## Usage
Run validation from Python (with `evals/` on `PYTHONPATH`):
```powershell
python -c "import sys; sys.path.insert(0, 'evals'); from agent_validators import VALIDATORS; res = VALIDATORS['<agent>'](open('<artifact_path>', encoding='utf-8').read()); print(res)"
```
Block stage transition whenever `res.passed` is `False` and surface `res.errors`.
