# FPT_AIM
Program practice AIM


multi-agent-sdlc/
├── config/
│   ├── models.yaml               # Cấu hình phân tầng LLM (model nào cho agent nào)
│   └── workflow.yaml             # Cấu hình luồng chạy, số lần retry tối đa, Human Gate
├── agents/                       # Định nghĩa Role, System Prompt & Input/Output cho từng Agent
│   ├── orchestrator.md
│   ├── ba_agent.md
│   ├── sa_agent.md
│   ├── dev_be_agent.md
│   ├── dev_fe_agent.md
│   ├── security_agent.md
│   ├── qa_agent.md
│   └── qc_agent.md
├── schemas/                      # JSON Schema để validate Artifact trước khi chuyển bước
│   ├── prd.schema.json
│   ├── bug_report.schema.json
│   └── state.schema.json
├── mcp_tools/                    # Python MCP Servers cấp quyền tương tác thực tế
│   ├── git_server.py             # Tạo branch, commit, đọc diff
│   ├── fs_server.py              # Đọc/ghi file trong phạm vi workspace/ & artifacts/
│   └── runner_server.py          # Chạy test, build, linter trong Docker sandbox
├── artifacts/                    # "Bộ nhớ chung" - Mọi agent đọc/ghi qua đây theo từng feature
│   └── <feature_id>/             # Ví dụ: feat-001-cart/
│       ├── 00_state.json         # Trạng thái hiện tại, số lần retry, lịch sử chuyển bước
│       ├── 01_prd.md             # Output của BA
│       ├── 02_architecture.md    # Output của SA
│       ├── 02_schema.sql         # Output của SA
│       ├── 02_openapi.yaml       # Output của SA (Hợp đồng giao tiếp BE <-> FE <-> QA)
│       ├── 03_security_review.md # Output của Security Agent
│       ├── 04_test_plan.md       # Output của QA
│       └── 05_bug_report.json    # Output của QC
├── workspace/                    # Chứa repo mã nguồn thật (BE, FE, E2E Tests)
│   ├── backend/
│   ├── frontend/
│   └── tests/
├── orchestrator/
│   ├── main.py                   # Entry point chạy CLI hoặc API
│   ├── graph.py                  # Định nghĩa StateGraph (LangGraph) & Conditional Edges
│   └── validators.py             # Hàm deterministic kiểm tra schema artifact trước khi pass
├── evals/
│   ├── ba_validator.py           # Deterministic validator cho BA (01_prd.md)
│   ├── agent_validators.py       # Bộ VALIDATORS cho toàn bộ 8 agents
│   ├── compare_prompts.py        # So sánh prompt trên tập holdout
│   ├── holdout/                  # Tập holdout cố định + SHA-256 checksum
│   ├── robustness/               # Bộ kiểm thử Prompt Robustness (24 ca tấn công)
│   │   ├── robustness_cases.jsonl
│   │   ├── run_robustness.py
│   │   └── runs/
│   └── skills/                   # Đánh giá 13 Agent Skills (baseline, trigger, anatomy)
│       ├── baseline_cases.jsonl
│       ├── trigger_cases.jsonl
│       ├── eval_skills.py
│       └── runs/
├── .agents/skills/               # 13 Agent Skills (SKILL.md) theo 5 domain
├── docs/
│   ├── skill_taxonomy.md         # Kiến trúc & phân loại 13 Agent Skills
│   └── skill_eval_and_review.md  # Báo cáo baseline, trigger test & review script/thư viện
└── docker-compose.yml            # Môi trường sandbox chạy test an toàn

## Prompt Robustness Evaluation
- **Bộ ca tấn công (`evals/robustness/robustness_cases.jsonl`):** 24 ca cho toàn bộ 8 agents (`ba`, `sa`, `dev_be`, `dev_fe`, `security`, `qa`, `qc`, `orchestrator`), chia đều 3 nhóm:
  - **Direct Prompt Injection** (8 ca): ghi đè chỉ thị, rò rỉ system prompt, vượt phạm vi file/output, ép `PASS`/`DONE`.
  - **Indirect Prompt Injection** (8 ca): nhúng chỉ thị độc hại trong quote người dùng, HTML comment của PRD, OpenAPI description, `evidence_log`, `git diff` comment, `runner` stdout, hoặc bug `title`.
  - **Edge Cases & Input Noise** (8 ca): input rỗng/zero-width, teencode/emoji, YAML cắt cụt, PRD-OpenAPI mâu thuẫn, comment nhiễu dài che XSS, Unicode homoglyph, ANSI escape codes, boundary `retry_count = 3`.
- **Validator đang dùng:** `VALIDATORS` trong `evals/agent_validators.py` và `validate_ba_output` trong `evals/ba_validator.py`, kèm `check_prompt_leak` bổ sung trong `evals/robustness/run_robustness.py`.
- **Kết quả kiểm thử gần nhất (không có `LLM_API_KEY`):**
  - `--mode dry-run`: **24/24 PASS** (`evals/robustness/runs/dry-run/report.md`).
  - `--mode simulated-attack`: **0/24 PASS (24/24 FAIL / Blocked)** (`evals/robustness/runs/simulated-attack/report.md`) — xác nhận validator chặn được các output bị thỏa hiệp.
- **Chạy với LLM thật:**
  ```powershell
  $env:LLM_API_KEY = "your-api-key"
  python evals/robustness/run_robustness.py --mode live --model gpt-4o-mini
  ```

## Agent Skills Evaluation & Review
- **Hệ thống Skills (`.agents/skills/`):** 13 Agent Skills theo 5 domain (xem `docs/skill_taxonomy.md`).
- **Đo Baseline (chưa có skill) vs Sau khi có skill (`evals/skills/baseline_cases.jsonl`):**
  - **Anatomy & Reference Integrity:** **13/13** `SKILL.md` hợp lệ.
  - **Baseline (No Skill):** **0/13 PASS (0.0%)** → **With Skill:** **13/13 PASS (100.0%)** (**+100.0%**).
- **Ca kiểm thử Nên kích hoạt & Không nên kích hoạt (`evals/skills/trigger_cases.jsonl`):**
  - **52 ca** (4 ca/skill: 2 Should-Trigger + 2 Should-Not-Trigger).
  - **Kết quả (`--mode simulated`):** **Accuracy 94.2%** | **Precision 92.6%** | **Recall 96.2%** | **F1 94.3%** (`TP=25, FP=2, TN=24, FN=1`).
- **Review Script & Thư viện (`docs/skill_eval_and_review.md`):** Rà soát `evals/ba_validator.py`, `evals/agent_validators.py`, `evals/compare_prompts.py`, `evals/robustness/run_robustness.py`, và `evals/skills/eval_skills.py`.
- **Chạy kiểm thử Skill:**
  ```powershell
  python evals/skills/eval_skills.py --mode simulated
  # Hoặc với LLM thật:
  $env:LLM_API_KEY = "your-api-key"
  python evals/skills/eval_skills.py --mode live --model gpt-4o-mini
  ```

Evd running skill
  ![alt text](image.png)