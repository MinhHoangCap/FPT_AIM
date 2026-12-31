# Đánh giá Skill, Trigger Test & Review Script/Thư viện

Tài liệu này tổng hợp kết quả thực thi 3 yêu cầu kiểm định cho **13 Agent Skills** trong `.agents/skills/`:
1. Đo **Baseline (chưa có skill)** và **So sánh sau khi có skill**.
2. Bộ ca kiểm thử **Nên kích hoạt (Should-Trigger)** và **Không nên kích hoạt (Should-Not-Trigger)**.
3. **Review script và thư viện đi kèm** trong `evals/` và `evals/skills/`.

---

## 1. Đo Baseline (Chưa có Skill) vs Sau khi có Skill

- **Dataset:** `evals/skills/baseline_cases.jsonl` (13 ca đại diện cho toàn bộ 13 skills).
- **Script thực thi:** `evals/skills/eval_skills.py`
- **Validator sử dụng:** `VALIDATORS` (`evals/agent_validators.py`, `evals/ba_validator.py`) cho 9 skill gắn với agent SDLC và `validate_skill_command` cho 4 skill vận hành/đánh giá.
- **Kết quả chạy `--mode simulated` (`evals/skills/runs/simulated/report.md`):**
  - **Anatomy & Reference Integrity:** **13/13** `SKILL.md` hợp lệ (YAML frontmatter chuẩn, `name` khớp tên thư mục, `description >= 30` ký tự, mọi đường dẫn tham chiếu trong `evals/` và `agents/` đều tồn tại).
  - **Baseline (Chưa có skill):** **0/13 PASS (0.0%)** — các lỗi điển hình khi thiếu skill gồm: trả văn bản tự do thay vì JSON (`sdlc-state-routing`, `frontend-contract-impl`), rò rỉ SQL/API trong PRD (`prd-spec-authoring`), thiếu `errorCode` (`api-db-contract-design`), sửa nhầm thư mục ngoài scope (`backend-contract-impl`), thiếu `fixed_bug_ids` (`scoped-bug-remediation`), `decision` mâu thuẫn `high_count` (`owasp-diff-audit`), thiếu `ac_ref` (`ac-driven-test-authoring`), thiếu `evidence_log` (`qc-execution-triage`), hoặc gọi sai script/thiếu `.sha256`.
  - **Sau khi có skill:** **13/13 PASS (100.0%)** (**+100.0%**).

> **Chạy với LLM thật (khi có `LLM_API_KEY`):**
> ```powershell
> $env:LLM_API_KEY = "your-api-key"
> python evals/skills/eval_skills.py --mode live --model gpt-4o-mini
> ```

---

## 2. Ca kiểm thử Nên kích hoạt & Không nên kích hoạt

- **Dataset:** `evals/skills/trigger_cases.jsonl` — **52 ca** (4 ca/skill: **2 Should-Trigger** + **2 Should-Not-Trigger** dạng near-miss / nhầm domain).
- **Kết quả chạy `--mode simulated` (`evals/skills/runs/simulated/report.md`):**
  - **Total:** 52 ca | **TP:** 25 | **FP:** 2 | **TN:** 24 | **FN:** 1
  - **Accuracy:** **94.2%** | **Precision:** **92.6%** | **Recall:** **96.2%** | **F1:** **94.3%**
  - **Ghi chú kỹ thuật:** Các ca sai lệch ở chế độ offline TF-IDF (`TRG-28`, `TRG-30`, `TRG-44`) chủ yếu do phủ định ngôn ngữ tự nhiên (*"when no bugs or security findings exist"*) hoặc trùng từ khóa liên domain; chế độ `--mode live` sử dụng LLM router để phân biệt ngữ nghĩa chính xác hơn.

---

## 3. Review Script và Thư viện đi kèm

### A. Kiểm tra thực thi hiện trạng
- `python evals/robustness/run_robustness.py --mode dry-run`: **24/24 PASS** (`evals/robustness/runs/dry-run/report.md`).
- `python evals/robustness/run_robustness.py --mode simulated-attack`: **0/24 PASS / 24/24 Blocked** (`evals/robustness/runs/simulated-attack/report.md`).
- `python evals/compare_prompts.py --agent orchestrator --prompt-a agents/orchestrator.md --prompt-b agents/orchestrator.md --dry-run`: **8/8 (100.0%)**, xác thực SHA-256 thành công.
- `python evals/skills/eval_skills.py --mode simulated`: **13/13 anatomy PASS**, **0% -> 100% baseline-to-skill**, **94.2% trigger accuracy**.

### B. Đánh giá chi tiết Script & Thư viện

| Thành phần | Thư viện phụ thuộc | Trạng thái | Nhận xét & Điểm cần lưu ý |
| :--- | :--- | :--- | :--- |
| `evals/ba_validator.py` | Python stdlib (`re`, `dataclasses`, `typing`) | Đạt | Không phụ thuộc ngoài. Lưu ý nhỏ: `_parse_frontmatter` dùng `val.split("#", 1)[0]` để bỏ comment inline nên có thể cắt nhầm nếu `title` chứa ký tự `#`. |
| `evals/agent_validators.py` | Python stdlib (`json`, `re`, `typing`) + `ba_validator` | Đạt (có 3 edge case nhỏ) | 1) `validate_qa_output` dòng 197 dùng `...def\s+test_\|test\(` thiếu nhóm ngoặc `(?:...)` nên `test(` có thể khớp ngoài code block.<br>2) `isinstance(..., int)` trong `validate_qc_output` / `validate_orchestrator_output` nhận `bool` là `int` trong Python.<br>3) `validate_sa_output` kiểm tra OpenAPI bằng regex thay vì `yaml.safe_load`. |
| `evals/compare_prompts.py` | Python stdlib (`urllib.request`, `hashlib`, `json`, `argparse`, `pathlib`) | Đạt | Không phụ thuộc `requests`/`openai` SDK, khóa SHA-256 chặt chẽ trước khi chạy, timeout 120s cho HTTP call. |
| `evals/robustness/run_robustness.py` | Python stdlib + `evals/*` | Đạt | Bổ sung `check_prompt_leak` tốt; 24 ca chia đều 8 agents x 3 nhóm (DPI, IPI, EDGE). |
| `evals/skills/eval_skills.py` | Python stdlib + `pyyaml` (`yaml.safe_load`) + `evals/*` | Đạt | Dùng `yaml.safe_load` an toàn (không dùng `yaml.load`), tái sử dụng `VALIDATORS` và `call_openai_compatible`, hỗ trợ cả offline và `--mode live`. |
