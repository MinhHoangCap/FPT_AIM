---
name: sdlc-state-routing
description: >-
  Manage SDLC workflow state transitions in artifacts/<feature_id>/00_state.json,
  enforce retry limits (max 3), and route to HUMAN_GATE or ESCALATE_TO_HUMAN.
  Use when initializing a feature or advancing stages between SDLC agents.
disable-model-invocation: true
---

# SDLC State Routing

## Scope & Constraints
- Only update `artifacts/<feature_id>/00_state.json`. Never author PRD, architecture, source code, or test cases.
- Never skip deterministic artifact validation before transitioning stages.
- Valid `current_stage` values: `BA`, `SA`, `DEV_PARALLEL`, `SECURITY`, `QA`, `QC`, `HUMAN_GATE`, `DONE`, `ESCALATE_TO_HUMAN`.

## Routing Rules
1. **New feature**: Initialize `current_stage: "BA"`, `next_agents: ["BA_AGENT"]`, `retry_count: 0`, `requires_human_approval: false`.
2. **BA complete (`01_prd.md` valid, `status: "DRAFT"`)**: Transition to `HUMAN_GATE`, `next_agents: []`, `requires_human_approval: true`.
3. **Human approved (`01_prd.md` `status: "APPROVED"`)**: Transition to `SA`, `next_agents: ["SA_AGENT"]`, `requires_human_approval: false`.
4. **QC or Security `FAIL`**:
   - If `retry_count >= 3`: Immediately transition to `ESCALATE_TO_HUMAN`, `next_agents: []`, `requires_human_approval: true`.
   - If `retry_count < 3`: Increment `retry_count` by 1 and route `next_agents` to the exact `assigned_to` agents (`DEV_BE`, `DEV_FE`, or `QA`) listed in the findings/bug report.

## Output Schema (`00_state.json`)
Output valid JSON only:
```json
{
  "feature_id": "FEAT-XXX",
  "current_stage": "BA | SA | DEV_PARALLEL | SECURITY | QA | QC | HUMAN_GATE | DONE | ESCALATE_TO_HUMAN",
  "next_agents": ["AGENT_NAME"],
  "retry_count": 0,
  "decision_reason": "Brief reason for transition",
  "requires_human_approval": false
}
```
