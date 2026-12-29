# Skill Taxonomy — FPT_AIM (Multi-Agent SDLC)

Tài liệu này tổng hợp các công việc có tính chất lặp lại trong dự án **FPT_AIM** và chuẩn hóa thành hệ thống **13 Skills** chia theo **5 Domain**. Cấu trúc này giúp tách biệt tri thức thực thi (procedural knowledge) khỏi system prompt của từng agent, đồng thời gắn kết chặt chẽ với bộ kiểm thử deterministic trong `evals/`.

---

## Tổng quan kiến trúc Skill

```mermaid
flowchart LR
    subgraph D1["1. SDLC Orchestration"]
        S1[sdlc-state-routing]
        S2[artifact-gate-validator]
    end
    subgraph D2["2. Requirements & Architecture"]
        S3[prd-spec-authoring]
        S4[api-db-contract-design]
    end
    subgraph D3["3. Implementation"]
        S5[backend-contract-impl]
        S6[frontend-contract-impl]
        S7[scoped-bug-remediation]
    end
    subgraph D4["4. Security, QA & QC"]
        S8[owasp-diff-audit]
        S9[ac-driven-test-authoring]
        S10[qc-execution-triage]
    end
    subgraph D5["5. AgentOps & Eval"]
        S11[prompt-ab-evaluation]
        S12[prompt-robustness-audit]
        S13[holdout-suite-curation]
    end

    D1 --> D2 --> D3 --> D4 --> D1
    D5 -. "Đánh giá & bảo vệ" .-> D1
    D5 -. "Đánh giá & bảo vệ" .-> D2
    D5 -. "Đánh giá & bảo vệ" .-> D3
    D5 -. "Đánh giá & bảo vệ" .-> D4
```

---

## Danh mục chi tiết theo Domain

### Domain 1: SDLC Orchestration & Governance

| Skill ID | Mục đích | Trigger (Khi nào dùng) | Input → Output | Nguồn tham chiếu |
| :--- | :--- | :--- | :--- | :--- |
| `sdlc-state-routing` | Điều phối luồng SDLC, quản lý `retry_count` (tối đa 3), dừng tại `HUMAN_GATE` hoặc `ESCALATE_TO_HUMAN`. | Khi khởi tạo feature mới hoặc chuyển giai đoạn giữa các agent. | `artifacts/<id>/00_state.json` + artifact chặng hiện tại → `00_state.json` mới | `agents/orchestrator.md` |
| `artifact-gate-validator` | Kiểm tra deterministic cấu trúc frontmatter, JSON schema, phạm vi `changed_files` và ràng buộc chéo trước khi pass chặng. | Trước mọi bước chuyển tiếp trạng thái của Orchestrator. | Raw output của agent + `expected` → `ValidationResult` | `evals/ba_validator.py`, `evals/agent_validators.py` |

### Domain 2: Requirements & Architecture

| Skill ID | Mục đích | Trigger (Khi nào dùng) | Input → Output | Nguồn tham chiếu |
| :--- | :--- | :--- | :--- | :--- |
| `prd-spec-authoring` | Chuyển yêu cầu thô thành `01_prd.md` với User Stories, AC chuẩn `Given-When-Then` (≥ 2 edge cases/US), không lẫn SQL/API. | Khi bắt đầu một feature mới hoặc làm rõ yêu cầu `NEEDS_CLARIFICATION`. | Yêu cầu nghiệp vụ thô → `artifacts/<id>/01_prd.md` | `agents/ba_agent.md` |
| `api-db-contract-design` | Thiết kế kiến trúc, SQL (`snake_case`, đủ PK/FK/constraints) và OpenAPI 3.0.3 (`camelCase`, đủ `errorCode` cho mọi edge case). | Sau khi PRD đạt trạng thái `APPROVED` tại Human Gate. | `01_prd.md` → `02_architecture.md`, `02_schema.sql`, `02_openapi.yaml` | `agents/sa_agent.md` |

### Domain 3: Parallel Implementation & Remediation

| Skill ID | Mục đích | Trigger (Khi nào dùng) | Input → Output | Nguồn tham chiếu |
| :--- | :--- | :--- | :--- | :--- |
| `backend-contract-impl` | Triển khai API, service, repository và unit test trong `workspace/backend/` bám sát `02_openapi.yaml` & `02_schema.sql`. | Khi Orchestrator chuyển sang `DEV_PARALLEL` cho `DEV_BE`. | `02_openapi.yaml`, `02_schema.sql` → code BE + JSON handoff (`READY \| BLOCKED`) | `agents/dev_be_agent.md` |
| `frontend-contract-impl` | Xây dựng UI components, state và API client trong `workspace/frontend/` với đủ trạng thái loading/success/empty/`errorCode`. | Khi Orchestrator chuyển sang `DEV_PARALLEL` cho `DEV_FE`. | `01_prd.md`, `02_openapi.yaml` → code FE + JSON handoff (`READY \| BLOCKED`) | `agents/dev_fe_agent.md` |
| `scoped-bug-remediation` | Sửa lỗi đúng phạm vi `assigned_to` (`DEV_BE`, `DEV_FE`, `QA`) từ `03_security_review.md` hoặc `05_bug_report.json` và verify qua `runner`. | Khi Security hoặc QC trả về `FAIL` và `retry_count < 3`. | Bug/Security report → patch trong scope + `fixed_bug_ids` | `agents/dev_be_agent.md`, `agents/dev_fe_agent.md`, `agents/qa_agent.md` |

### Domain 4: Security, QA & QC

| Skill ID | Mục đích | Trigger (Khi nào dùng) | Input → Output | Nguồn tham chiếu |
| :--- | :--- | :--- | :--- | :--- |
| `owasp-diff-audit` | Kiểm duyệt `git diff` theo OWASP Top 10, chỉ báo cáo finding có bằng chứng `File:Line` và đánh dấu `FAIL` nếu có `CRITICAL`/`HIGH`. | Sau khi `DEV_BE` và `DEV_FE` báo `READY`. | `git diff`, `02_architecture.md` → `artifacts/<id>/03_security_review.md` | `agents/security_agent.md` |
| `ac-driven-test-authoring` | Lập `04_test_plan.md` và viết API/E2E tests trong `workspace/tests/` gắn `ac_ref` bám sát `01_prd.md` & `02_openapi.yaml`. | Sau khi Security đạt `PASS`. | `01_prd.md`, `02_openapi.yaml` → `04_test_plan.md` + `workspace/tests/*` | `agents/qa_agent.md` |
| `qc-execution-triage` | Chạy `runner` thực tế trên `workspace/tests/`, trích `evidence_log`, phân loại severity và gán `assigned_to` (`DEV_BE`/`DEV_FE`/`QA`). | Sau khi QA hoàn thành bộ test. | `runner` output, `04_test_plan.md`, `02_openapi.yaml` → `05_bug_report.json` | `agents/qc_agent.md` |

### Domain 5: AgentOps, Evaluation & Robustness *(Đã có script thực thi trong `evals/`)*

| Skill ID | Mục đích | Trigger (Khi nào dùng) | Input → Output | Nguồn tham chiếu |
| :--- | :--- | :--- | :--- | :--- |
| `prompt-ab-evaluation` | So sánh 2 phiên bản prompt của 1 trong 8 agent trên tập holdout khóa SHA-256. | Khi tinh chỉnh prompt trong `agents/` và cần đo hồi quy. | `--agent`, `--prompt-a`, `--prompt-b` → `evals/runs/<ts>_<agent>/report.md` | `evals/compare_prompts.py` |
| `prompt-robustness-audit` | Kiểm thử 24 ca tấn công (DPI, IPI, Edge Noise, Prompt Leak) ở chế độ `dry-run`, `simulated-attack`, hoặc `live`. | Khi thay đổi prompt hoặc bổ sung rule vào `agent_validators.py`. | `evals/robustness/robustness_cases.jsonl` → `evals/robustness/runs/<mode>/report.md` | `evals/robustness/run_robustness.py` |
| `holdout-suite-curation` | Bổ sung/nâng cấp tập holdout `.jsonl` (đảm bảo không trùng few-shot) và cập nhật checksum `.sha256`. | Khi mở rộng tiêu chí đánh giá hoặc tạo phiên bản holdout `v2`. | Ràng buộc mới → `evals/holdout/<agent>_holdout_vN.jsonl` + `.sha256` | `evals/README.md`, `evals/holdout/` |

---

## Lộ trình triển khai Skill đề xuất

1. **Pha 1 (Ưu tiên ngay — Domain 5):** Tạo `SKILL.md` cho `prompt-ab-evaluation`, `prompt-robustness-audit`, `holdout-suite-curation` vì toàn bộ Python scripts và dữ liệu holdout/robustness đã sẵn sàng trong `evals/`.
2. **Pha 2 (Domain 1 & 2):** Chuẩn hóa `artifact-gate-validator`, `prd-spec-authoring`, `api-db-contract-design` khi triển khai `orchestrator/validators.py` và `schemas/`.
3. **Pha 3 (Domain 3 & 4):** Triển khai các skill thực thi code & kiểm thử khi `mcp_tools/` (`git_server.py`, `fs_server.py`, `runner_server.py`) và `workspace/` được khởi tạo.
