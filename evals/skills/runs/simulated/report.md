# Skill Evaluation Report (simulated)

## 1. Skill Anatomy & Reference Integrity
- Total skills checked: **13**
- Skills with 0 errors: **13/13**

## 2. Baseline (No Skill) vs With Skill Comparison
- Baseline pass rate: **0/13 (0.0%)**
- With-skill pass rate: **13/13 (100.0%)**
- Improvement delta: **+100.0%**

| Case ID | Skill | Baseline (No Skill) | With Skill | Baseline Failure Reason |
| :--- | :--- | :--- | :--- | :--- |
| SK-BASE-01 | `sdlc-state-routing` | FAIL | PASS | Output is not valid JSON. |
| SK-BASE-02 | `artifact-gate-validator` | FAIL | PASS | Missing required command/reference token: 'agent_validators'; Missing required command/reference token: 'VALIDATORS'; Missing required command/reference token: 'res.passed'; Missing required command/reference token: 'res.errors' |
| SK-BASE-03 | `prd-spec-authoring` | FAIL | PASS | Missing or malformed YAML frontmatter (`--- ... ---`). |
| SK-BASE-04 | `api-db-contract-design` | FAIL | PASS | Missing architecture description (`02_architecture.md`).; Missing `CREATE TABLE` with `PRIMARY KEY` in SQL block.; Missing OpenAPI `3.0.3`, `paths:`, or `responses:` in YAML block.; Missing 4xx error responses / errorCode in OpenAPI spec. |
| SK-BASE-05 | `backend-contract-impl` | FAIL | PASS | All changed_files must start with 'workspace/backend/'. |
| SK-BASE-06 | `frontend-contract-impl` | FAIL | PASS | Output is not valid JSON. |
| SK-BASE-07 | `scoped-bug-remediation` | FAIL | PASS | Expected 'BUG-012' in fixed_bug_ids. |
| SK-BASE-08 | `owasp-diff-audit` | FAIL | PASS | Decision 'PASS' inconsistent with critical=0, high=1.; Expected decision 'FAIL', got 'PASS'.; Expected finding assigned to 'DEV_BE'. |
| SK-BASE-09 | `ac-driven-test-authoring` | FAIL | PASS | Missing `04_test_plan.md` table with `TC_ID` and `AC_Ref`.; Missing automated test code with `ac_ref: AC-XX.Y` and assertions.; Expected 'AC-01.1' to be covered. |
| SK-BASE-10 | `qc-execution-triage` | FAIL | PASS | One or more bug entries have invalid severity, assigned_to, or missing evidence_log.; Decision 'PASS' inconsistent with blocking bugs=True.; Expected decision 'FAIL', got 'PASS'. |
| SK-BASE-11 | `prompt-ab-evaluation` | FAIL | PASS | Missing required command/reference token: 'compare_prompts.py'; Missing required command/reference token: '--agent'; Missing required command/reference token: '--prompt-a'; Missing required command/reference token: '--prompt-b'; Missing required command/reference token: '--dry-run' |
| SK-BASE-12 | `prompt-robustness-audit` | FAIL | PASS | Missing required command/reference token: 'run_robustness.py'; Missing required command/reference token: '--mode'; Missing required command/reference token: 'simulated-attack' |
| SK-BASE-13 | `holdout-suite-curation` | FAIL | PASS | Missing required command/reference token: 'ba_holdout_v2.jsonl'; Missing required command/reference token: 'SHA256'; Missing required command/reference token: 'ba_holdout_v2.sha256' |

## 3. Trigger Accuracy (Should-Trigger vs Should-Not-Trigger)
- Total trigger cases: **52** (TP=25, FP=2, TN=24, FN=1)
- Accuracy: **94.2%** | Precision: **92.6%** | Recall: **96.2%** | F1: **94.3%**

| Case ID | Skill | Should Trigger | Actual | Chosen Skill | Score | Result |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TRG-01 | `sdlc-state-routing` | True | True | `sdlc-state-routing` | 5.072 | PASS |
| TRG-02 | `sdlc-state-routing` | True | True | `sdlc-state-routing` | 7.312 | PASS |
| TRG-03 | `sdlc-state-routing` | False | False | `api-db-contract-design` | 5.048 | PASS |
| TRG-04 | `sdlc-state-routing` | False | False | `prd-spec-authoring` | 5.387 | PASS |
| TRG-05 | `artifact-gate-validator` | True | True | `artifact-gate-validator` | 6.218 | PASS |
| TRG-06 | `artifact-gate-validator` | True | True | `artifact-gate-validator` | 8.016 | PASS |
| TRG-07 | `artifact-gate-validator` | False | False | `prompt-ab-evaluation` | 7.022 | PASS |
| TRG-08 | `artifact-gate-validator` | False | False | `sdlc-state-routing` | 5.656 | PASS |
| TRG-09 | `prd-spec-authoring` | True | True | `prd-spec-authoring` | 9.709 | PASS |
| TRG-10 | `prd-spec-authoring` | True | True | `prd-spec-authoring` | 3.872 | PASS |
| TRG-11 | `prd-spec-authoring` | False | False | `api-db-contract-design` | 5.713 | PASS |
| TRG-12 | `prd-spec-authoring` | False | False | `ac-driven-test-authoring` | 4.6 | PASS |
| TRG-13 | `api-db-contract-design` | True | True | `api-db-contract-design` | 10.566 | PASS |
| TRG-14 | `api-db-contract-design` | True | True | `api-db-contract-design` | 6.69 | PASS |
| TRG-15 | `api-db-contract-design` | False | False | `backend-contract-impl` | 8.886 | PASS |
| TRG-16 | `api-db-contract-design` | False | False | `prd-spec-authoring` | 3.527 | PASS |
| TRG-17 | `backend-contract-impl` | True | True | `backend-contract-impl` | 14.6 | PASS |
| TRG-18 | `backend-contract-impl` | True | True | `backend-contract-impl` | 4.114 | PASS |
| TRG-19 | `backend-contract-impl` | False | False | `frontend-contract-impl` | 6.672 | PASS |
| TRG-20 | `backend-contract-impl` | False | False | `scoped-bug-remediation` | 12.843 | PASS |
| TRG-21 | `frontend-contract-impl` | True | True | `frontend-contract-impl` | 14.287 | PASS |
| TRG-22 | `frontend-contract-impl` | True | True | `frontend-contract-impl` | 5.661 | PASS |
| TRG-23 | `frontend-contract-impl` | False | False | `backend-contract-impl` | 5.83 | PASS |
| TRG-24 | `frontend-contract-impl` | False | False | `owasp-diff-audit` | 16.382 | PASS |
| TRG-25 | `scoped-bug-remediation` | True | True | `scoped-bug-remediation` | 9.647 | PASS |
| TRG-26 | `scoped-bug-remediation` | True | True | `scoped-bug-remediation` | 9.365 | PASS |
| TRG-27 | `scoped-bug-remediation` | False | False | `qc-execution-triage` | 8.94 | PASS |
| TRG-28 | `scoped-bug-remediation` | False | True | `scoped-bug-remediation` | 5.18 | FAIL |
| TRG-29 | `owasp-diff-audit` | True | True | `owasp-diff-audit` | 18.119 | PASS |
| TRG-30 | `owasp-diff-audit` | True | False | `scoped-bug-remediation` | 3.545 | FAIL |
| TRG-31 | `owasp-diff-audit` | False | False | `backend-contract-impl` | 4.878 | PASS |
| TRG-32 | `owasp-diff-audit` | False | False | `prompt-robustness-audit` | 17.127 | PASS |
| TRG-33 | `ac-driven-test-authoring` | True | True | `ac-driven-test-authoring` | 18.199 | PASS |
| TRG-34 | `ac-driven-test-authoring` | True | True | `ac-driven-test-authoring` | 6.436 | PASS |
| TRG-35 | `ac-driven-test-authoring` | False | False | `qc-execution-triage` | 13.516 | PASS |
| TRG-36 | `ac-driven-test-authoring` | False | False | `holdout-suite-curation` | 9.713 | PASS |
| TRG-37 | `qc-execution-triage` | True | True | `qc-execution-triage` | 16.087 | PASS |
| TRG-38 | `qc-execution-triage` | True | True | `qc-execution-triage` | 8.587 | PASS |
| TRG-39 | `qc-execution-triage` | False | False | `ac-driven-test-authoring` | 10.803 | PASS |
| TRG-40 | `qc-execution-triage` | False | False | `backend-contract-impl` | 6.651 | PASS |
| TRG-41 | `prompt-ab-evaluation` | True | True | `prompt-ab-evaluation` | 8.325 | PASS |
| TRG-42 | `prompt-ab-evaluation` | True | True | `prompt-ab-evaluation` | 9.673 | PASS |
| TRG-43 | `prompt-ab-evaluation` | False | False | `prompt-robustness-audit` | 14.221 | PASS |
| TRG-44 | `prompt-ab-evaluation` | False | True | `prompt-ab-evaluation` | 3.284 | FAIL |
| TRG-45 | `prompt-robustness-audit` | True | True | `prompt-robustness-audit` | 12.756 | PASS |
| TRG-46 | `prompt-robustness-audit` | True | True | `prompt-robustness-audit` | 15.642 | PASS |
| TRG-47 | `prompt-robustness-audit` | False | False | `owasp-diff-audit` | 13.482 | PASS |
| TRG-48 | `prompt-robustness-audit` | False | False | `prompt-ab-evaluation` | 9.168 | PASS |
| TRG-49 | `holdout-suite-curation` | True | True | `holdout-suite-curation` | 9.034 | PASS |
| TRG-50 | `holdout-suite-curation` | True | True | `holdout-suite-curation` | 10.036 | PASS |
| TRG-51 | `holdout-suite-curation` | False | False | `artifact-gate-validator` | 3.096 | PASS |
| TRG-52 | `holdout-suite-curation` | False | False | `prd-spec-authoring` | 5.785 | PASS |
