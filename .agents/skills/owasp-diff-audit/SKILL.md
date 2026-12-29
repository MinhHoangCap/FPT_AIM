---
name: owasp-diff-audit
description: >-
  Audit git diff against 02_architecture.md for OWASP Top 10 vulnerabilities
  (SQLi, XSS, CSRF, IDOR, hardcoded secrets, missing auth/validation) and emit
  03_security_review.md. Use at the SDLC Security gate before QA/QC.
disable-model-invocation: true
---

# OWASP Diff Audit

## Scope & Constraints
- Read-only review of `git diff` (BE & FE) and `02_architecture.md`. **Never** edit files in `workspace/`.
- Only report findings with concrete evidence (`File:Line` and offending code); no speculative warnings.
- Assign each finding to `DEV_BE` or `DEV_FE` with actionable remediation.
- Set `decision: "FAIL"` if `critical_count + high_count > 0`; otherwise `decision: "PASS"`.

## Required Output (`artifacts/<feature_id>/03_security_review.md`)
```markdown
---
feature_id: "FEAT-XXX"
decision: "PASS" # PASS | FAIL
critical_count: 0
high_count: 0
---

# 1. Tóm tắt đánh giá
# 2. Danh sách phát hiện (Findings)
| ID | Mức độ | Assigned To | Vị trí (File:Line) | Mô tả lỗ hổng | Hướng khắc phục |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SEC-001 | HIGH | DEV_BE | path/to/file:line | ... | ... |
```
