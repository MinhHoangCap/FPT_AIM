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
└── docker-compose.yml            # Môi trường sandbox chạy test an toàn