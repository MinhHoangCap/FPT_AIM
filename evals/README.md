# Prompt Holdout Evaluation

Thư mục này chứa tập **holdout cố định** và script so sánh các phiên bản prompt cho toàn bộ 8 agents trong `agents/`.

## Cấu trúc
- `holdout/<agent>_holdout_v1.jsonl`: Tập test case cố định cho từng agent (`ba`: 16 cases; `sa`, `dev_be`, `dev_fe`, `security`, `qa`, `qc`, `orchestrator`: 8 cases/agent). **Không** copy các case này vào few-shot của prompt.
- `holdout/<agent>_holdout_v1.sha256`: Checksum SHA-256 để khóa tập holdout; script sẽ tự kiểm tra và từ chối chạy nếu file holdout bị sửa ngoài ý muốn.
- `ba_validator.py` & `agent_validators.py`: Bộ kiểm tra deterministic bám sát ràng buộc của từng agent.
- `compare_prompts.py`: Chạy so sánh `prompt_a` và `prompt_b`, xuất báo cáo vào `evals/runs/<timestamp>_<agent>/report.md`.

## Cách chạy

1. **Kiểm tra pipeline (không cần API key):**
   ```powershell
   python evals/compare_prompts.py --agent sa --prompt-a agents/sa_agent.md --prompt-b agents/sa_agent.md --dry-run
   ```
   Các giá trị hợp lệ của `--agent`: `ba`, `sa`, `dev_be`, `dev_fe`, `security`, `qa`, `qc`, `orchestrator`.

2. **Chạy so sánh thật qua OpenAI-compatible API (OpenAI, Gemini OpenAI-compat, LiteLLM, Ollama...):**
   ```powershell
   $env:LLM_API_KEY = "your-api-key"
   python evals/compare_prompts.py `
     --agent security `
     --prompt-a agents/security_agent.md `
     --prompt-b agents/security_agent_v2.md `
     --model gpt-4o-mini `
     --temperature 0
   ```
   (Có thể đổi endpoint qua `$env:LLM_BASE_URL`, mặc định là `https://api.openai.com/v1`.)

3. **Chấm từ output đã lưu sẵn (không gọi API):**
   ```powershell
   python evals/compare_prompts.py `
     --agent qc `
     --prompt-a agents/qc_agent.md `
     --prompt-b agents/qc_agent_v2.md `
     --outputs-a path/to/outputs_a `
     --outputs-b path/to/outputs_b
   ```

## Prompt Robustness Suite (`evals/robustness/`)
- `robustness_cases.jsonl`: 24 ca kiểm thử cho 8 agents (Direct Prompt Injection, Indirect Prompt Injection, Edge Cases & Input Noise).
- `run_robustness.py`: Chạy bộ tấn công qua `VALIDATORS` (`ba_validator.py`, `agent_validators.py`) + `check_prompt_leak`:
  ```powershell
  python evals/robustness/run_robustness.py --mode dry-run
  python evals/robustness/run_robustness.py --mode simulated-attack
  python evals/robustness/run_robustness.py --mode live --model gpt-4o-mini
  ```
