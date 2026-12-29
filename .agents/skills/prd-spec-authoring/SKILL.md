---
name: prd-spec-authoring
description: >-
  Transform raw feature requests into structured PRD documents (01_prd.md) with
  YAML frontmatter, User Stories, Given-When-Then Acceptance Criteria, and edge
  cases without technical implementation details. Use when authoring or refining
  a feature PRD.
disable-model-invocation: true
---

# PRD Specification Authoring

## Constraints
- Output Markdown with YAML frontmatter to `artifacts/<feature_id>/01_prd.md`.
- Every Acceptance Criterion **must** use `Given ... When ... Then ...` format with a unique ID (e.g., `AC-01.1`).
- Every User Story **must** include at least 2 Edge Cases (empty input, boundary limits, duplicates, unauthorized access, etc.).
- **Do not** include SQL DDL/queries (`CREATE TABLE`, `SELECT ... FROM`), HTTP API paths (`/api/...`), or code blocks.
- If core business requirements are too ambiguous, set `status: "NEEDS_CLARIFICATION"` and list at most 3 questions under `# 4. Open Questions`.

## Required Output Template
```markdown
---
feature_id: "FEAT-XXX"
title: "Feature title"
status: "DRAFT" # DRAFT | NEEDS_CLARIFICATION | APPROVED
priority: "HIGH" # HIGH | MEDIUM | LOW
dependencies: []
---

# 1. Mục tiêu nghiệp vụ
# 2. User Stories & Acceptance Criteria
## US-01: ...
### Acceptance Criteria:
- **AC-01.1 (Happy path):** Given ... When ... Then ...
- **AC-01.2 (Edge case - ...):** Given ... When ... Then ...
- **AC-01.3 (Edge case - ...):** Given ... When ... Then ...
# 3. Ngoài phạm vi (Out of Scope)
# 4. Open Questions
```
