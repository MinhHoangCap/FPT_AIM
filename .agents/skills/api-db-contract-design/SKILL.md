---
name: api-db-contract-design
description: >-
  Design system architecture (02_architecture.md), SQL database schema
  (02_schema.sql), and OpenAPI 3.0.3 contracts (02_openapi.yaml) from an approved
  PRD. Use after 01_prd.md is APPROVED to establish the Single Source of Truth
  for BE, FE, and QA.
disable-model-invocation: true
---

# API & Database Contract Design

## Scope & Constraints
- Read `artifacts/<feature_id>/01_prd.md` and inspect `workspace/` (read-only). **Never** modify files in `workspace/`.
- Naming conventions: `snake_case` in SQL (`02_schema.sql`), `camelCase` in JSON API (`02_openapi.yaml`).
- `02_schema.sql` must define `PRIMARY KEY`, `FOREIGN KEY` references, data types, and constraints (`NOT NULL`, `UNIQUE`, `CHECK`).
- `02_openapi.yaml` must conform to **OpenAPI 3.0.3** and define both success responses and 4xx error responses (`errorCode`) mapped to every Edge Case in `01_prd.md`.

## Required Outputs (in `artifacts/<feature_id>/`)
1. `02_architecture.md`: Component flow diagram and list of BE/FE files to create or modify.
2. `02_schema.sql`: Pure valid SQL DDL script.
3. `02_openapi.yaml`: Pure valid OpenAPI 3.0.3 YAML specification.
