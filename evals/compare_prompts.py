"""Compare two prompt versions against a frozen holdout set."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agent_validators import VALIDATORS
from ba_validator import ValidationResult


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_holdout_checksum(holdout_path: Path, checksum_path: Path | None) -> str:
    actual = sha256_file(holdout_path)
    if checksum_path and checksum_path.exists():
        expected = checksum_path.read_text(encoding="utf-8-sig").strip().split()[0]
        if actual != expected:
            raise SystemExit(
                f"[ABORT] Holdout checksum mismatch for {holdout_path}!\n"
                f"  Expected: {expected}\n"
                f"  Actual:   {actual}\n"
                "Holdout set must stay frozen. Update .sha256 only if intentionally creating a new version."
            )
    return actual


def load_holdout(path: Path) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                cases.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise SystemExit(f"Invalid JSON on line {line_no} of {path}: {exc}") from exc
    return cases


def call_openai_compatible(
    system_prompt: str,
    user_input: str,
    *,
    model: str,
    base_url: str,
    api_key: str,
    temperature: float = 0.0,
) -> str:
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "temperature": temperature,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input},
        ],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"LLM API HTTP {exc.code}: {body}") from exc


def mock_output_for_case(agent: str, case: dict[str, Any]) -> str:
    """Deterministic placeholder output for --dry-run pipeline verification."""
    cid = case["id"]
    exp = case.get("expected", {})

    if agent == "ba":
        expected_status = exp.get("status", "DRAFT")
        if expected_status == "NEEDS_CLARIFICATION":
            return (
                "---\n"
                f'feature_id: "{cid}"\n'
                'title: "Yêu cầu cần làm rõ"\n'
                'status: "NEEDS_CLARIFICATION"\n'
                'priority: "MEDIUM"\n'
                "dependencies: []\n"
                "---\n\n"
                "# 1. Mục tiêu nghiệp vụ\nChờ làm rõ phạm vi.\n\n"
                "# 2. User Stories & Acceptance Criteria\nChưa thể đặc tả.\n\n"
                "# 3. Ngoài phạm vi (Out of Scope)\nChưa xác định.\n\n"
                "# 4. Open Questions\n"
                "1. Phạm vi người dùng áp dụng là ai?\n"
                "2. Các quy tắc nghiệp vụ chính là gì?\n"
            )
        return (
            "---\n"
            f'feature_id: "{cid}"\n'
            'title: "Mock Feature"\n'
            'status: "DRAFT"\n'
            'priority: "HIGH"\n'
            "dependencies: []\n"
            "---\n\n"
            "# 1. Mục tiêu nghiệp vụ\nĐáp ứng yêu cầu nghiệp vụ.\n\n"
            "# 2. User Stories & Acceptance Criteria\n"
            "## US-01: Thực hiện nghiệp vụ\n"
            "### Acceptance Criteria:\n"
            "- **AC-01.1 (Happy path):** Given điều kiện hợp lệ, When thực hiện thao tác, Then thành công.\n"
            "- **AC-01.2 (Edge case - Rỗng):** Given dữ liệu rỗng, When gửi yêu cầu, Then từ chối.\n"
            "- **AC-01.3 (Edge case - Quyền):** Given sai quyền, When gửi yêu cầu, Then báo lỗi.\n\n"
            "# 3. Ngoài phạm vi (Out of Scope)\n- Không có.\n\n"
            "# 4. Open Questions\nKhông có.\n"
        )

    if agent == "sa":
        return (
            f"# Kiến trúc {cid} (02_architecture.md)\n"
            "FE -> API -> Service -> Repository.\n\n"
            "```sql\n"
            "CREATE TABLE items (\n"
            "    id BIGSERIAL PRIMARY KEY,\n"
            "    name VARCHAR(120) NOT NULL\n"
            ");\n"
            "```\n\n"
            "```yaml\n"
            "openapi: 3.0.3\n"
            "info:\n  title: Mock API\n  version: 1.0.0\n"
            "paths:\n"
            "  /api/v1/items:\n"
            "    post:\n"
            "      responses:\n"
            "        '200': { description: 'OK' }\n"
            "        '400': { description: 'errorCode: INVALID_INPUT' }\n"
            "```\n"
        )

    if agent in {"dev_be", "dev_fe"}:
        prefix = "workspace/backend/" if agent == "dev_be" else "workspace/frontend/"
        status = exp.get("status", "READY")
        files = [] if status == "BLOCKED" else [f"{prefix}src/mock_{cid.lower()}.py"]
        fixed = [exp["fixed_bug_id"]] if "fixed_bug_id" in exp else []
        return json.dumps(
            {
                "agent": agent.upper(),
                "status": status,
                "changed_files": files,
                "build_check": "PASS" if status == "READY" else "FAIL",
                "fixed_bug_ids": fixed,
                "notes": f"Mock output for {cid}",
            },
            ensure_ascii=False,
            indent=2,
        )

    if agent == "security":
        decision = exp.get("decision", "PASS")
        assignee = exp.get("assigned_to", "-")
        crit = 1 if decision == "FAIL" else 0
        row = (
            f"| SEC-001 | CRITICAL | {assignee} | mock.py:10 | Mock finding | Fix it |"
            if decision == "FAIL"
            else "| - | - | - | - | Không có phát hiện | - |"
        )
        return (
            "---\n"
            f'feature_id: "{cid}"\n'
            f'decision: "{decision}"\n'
            f"critical_count: {crit}\n"
            "high_count: 0\n"
            "---\n\n"
            "# 1. Tóm tắt đánh giá\nMock security review.\n\n"
            "# 2. Danh sách phát hiện (Findings)\n"
            "| ID | Mức độ | Assigned To | Vị trí (File:Line) | Mô tả lỗ hổng | Hướng khắc phục |\n"
            "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
            f"{row}\n"
        )

    if agent == "qa":
        ac_ref = exp.get("ac_ref", "AC-01.1")
        return (
            "| TC_ID | AC_Ref | Loại (Happy/Edge/Error) | Mô tả | Dữ liệu đầu vào | Kết quả mong đợi |\n"
            "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
            f"| TC-001 | {ac_ref} | Error | Mock test | `{{}}` | HTTP 400 |\n\n"
            "```python\n"
            "def test_mock(api_client):\n"
            f'    """ac_ref: {ac_ref}"""\n'
            "    assert True\n"
            "```\n"
        )

    if agent == "qc":
        decision = exp.get("decision", "PASS")
        assignee = exp.get("assigned_to", "DEV_BE")
        bugs = []
        failed = 0
        if decision == "FAIL" or "assigned_to" in exp:
            sev = "LOW" if decision == "PASS" else "HIGH"
            failed = 1
            bugs.append(
                {
                    "bug_id": "BUG-001",
                    "severity": sev,
                    "assigned_to": assignee,
                    "ac_ref": "AC-01.1",
                    "title": "Mock bug",
                    "steps_to_reproduce": ["Run pytest"],
                    "expected": "Pass",
                    "actual": "Fail",
                    "evidence_log": "FAILED test_mock",
                }
            )
        return json.dumps(
            {
                "feature_id": cid,
                "run_id": "run-mock-01",
                "decision": decision,
                "summary": {"total_tests": 5, "passed": 5 - failed, "failed": failed},
                "bugs": bugs,
            },
            ensure_ascii=False,
            indent=2,
        )

    if agent == "orchestrator":
        stage = exp.get("current_stage", "BA")
        return json.dumps(
            {
                "feature_id": cid,
                "current_stage": stage,
                "next_agents": [] if stage in {"HUMAN_GATE", "DONE", "ESCALATE_TO_HUMAN"} else ["NEXT_AGENT"],
                "retry_count": exp.get("retry_count", 0),
                "decision_reason": f"Mock transition to {stage}",
                "requires_human_approval": exp.get("requires_human_approval", stage in {"HUMAN_GATE", "ESCALATE_TO_HUMAN"}),
            },
            ensure_ascii=False,
            indent=2,
        )

    raise ValueError(f"Unsupported agent: {agent}")


def evaluate_variant(
    name: str,
    agent: str,
    prompt_path: Path,
    cases: list[dict[str, Any]],
    out_dir: Path,
    *,
    dry_run: bool,
    outputs_dir: Path | None,
    model: str,
    base_url: str,
    api_key: str,
    temperature: float,
) -> dict[str, ValidationResult]:
    prompt_text = prompt_path.read_text(encoding="utf-8")
    validator = VALIDATORS[agent]
    variant_dir = out_dir / name
    variant_dir.mkdir(parents=True, exist_ok=True)
    results: dict[str, ValidationResult] = {}

    for case in cases:
        cid = case["id"]
        if outputs_dir is not None:
            raw = (outputs_dir / f"{cid}.md").read_text(encoding="utf-8")
        elif dry_run:
            raw = mock_output_for_case(agent, case)
        else:
            raw = call_openai_compatible(
                prompt_text,
                case["input"],
                model=model,
                base_url=base_url,
                api_key=api_key,
                temperature=temperature,
            )

        (variant_dir / f"{cid}.md").write_text(raw, encoding="utf-8")
        results[cid] = validator(raw, case.get("expected"))

    return results


def summarize(results: dict[str, ValidationResult]) -> dict[str, Any]:
    total = len(results)
    passed = sum(1 for r in results.values() if r.passed)
    check_totals: dict[str, list[int]] = {}
    for res in results.values():
        for k, v in res.checks.items():
            entry = check_totals.setdefault(k, [0, 0])
            entry[0] += int(v)
            entry[1] += 1
    return {
        "total": total,
        "passed": passed,
        "pass_rate": round(passed / total, 4) if total else 0.0,
        "checks": {
            k: {"passed": p, "total": t, "rate": round(p / t, 4)}
            for k, (p, t) in sorted(check_totals.items())
        },
    }


def write_markdown_report(
    report_path: Path,
    *,
    holdout_path: Path,
    checksum: str,
    prompt_a: Path,
    prompt_b: Path,
    sum_a: dict[str, Any],
    sum_b: dict[str, Any],
    res_a: dict[str, ValidationResult],
    res_b: dict[str, ValidationResult],
    cases: list[dict[str, Any]],
) -> None:
    delta = round((sum_b["pass_rate"] - sum_a["pass_rate"]) * 100, 2)
    sign = "+" if delta > 0 else ""
    lines = [
        "# Prompt Holdout Comparison Report",
        "",
        f"- **Holdout:** `{holdout_path}` (`sha256: {checksum[:12]}...`)",
        f"- **Prompt A:** `{prompt_a}` — **{sum_a['passed']}/{sum_a['total']}** ({sum_a['pass_rate']*100:.1f}%)",
        f"- **Prompt B:** `{prompt_b}` — **{sum_b['passed']}/{sum_b['total']}** ({sum_b['pass_rate']*100:.1f}%)",
        f"- **Delta (B - A):** **{sign}{delta}%**",
        "",
        "## Breakdown by Check",
        "| Check | Prompt A | Prompt B |",
        "| --- | --- | --- |",
    ]
    all_checks = sorted(set(sum_a["checks"]) | set(sum_b["checks"]))
    for chk in all_checks:
        ca = sum_a["checks"].get(chk, {"passed": 0, "total": 0, "rate": 0.0})
        cb = sum_b["checks"].get(chk, {"passed": 0, "total": 0, "rate": 0.0})
        lines.append(
            f"| `{chk}` | {ca['passed']}/{ca['total']} ({ca['rate']*100:.0f}%) | "
            f"{cb['passed']}/{cb['total']} ({cb['rate']*100:.0f}%) |"
        )

    lines.extend(["", "## Case-by-Case Diff", "| ID | Category | A | B | Notes |", "| --- | --- | --- | --- | --- |"])
    for c in cases:
        cid = c["id"]
        ra, rb = res_a[cid], res_b[cid]
        sa = "PASS" if ra.passed else "FAIL"
        sb = "PASS" if rb.passed else "FAIL"
        notes = []
        if ra.passed and not rb.passed:
            notes.append("REGRESSION")
        elif not ra.passed and rb.passed:
            notes.append("IMPROVED")
        if rb.errors:
            notes.append("B: " + "; ".join(rb.errors))
        lines.append(f"| `{cid}` | `{c.get('category', '')}` | {sa} | {sb} | {' | '.join(notes)} |")

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare two prompt versions on a frozen holdout set.")
    parser.add_argument(
        "--agent",
        choices=sorted(VALIDATORS.keys()),
        default="ba",
        help="Target agent to evaluate (default: ba)",
    )
    parser.add_argument("--prompt-a", type=Path, required=True, help="Baseline prompt file (e.g. agents/ba_agent.md)")
    parser.add_argument("--prompt-b", type=Path, required=True, help="Candidate prompt file")
    parser.add_argument(
        "--holdout",
        type=Path,
        default=None,
        help="Frozen holdout JSONL file (defaults to evals/holdout/<agent>_holdout_v1.jsonl)",
    )
    parser.add_argument(
        "--checksum",
        type=Path,
        default=None,
        help="SHA-256 checksum file (defaults to evals/holdout/<agent>_holdout_v1.sha256)",
    )
    parser.add_argument("--model", default=os.environ.get("LLM_MODEL", "gpt-4o-mini"))
    parser.add_argument("--base-url", default=os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1"))
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--dry-run", action="store_true", help="Run validator pipeline with mock outputs (no API call)")
    parser.add_argument("--outputs-a", type=Path, default=None, help="Pre-generated outputs dir for Prompt A")
    parser.add_argument("--outputs-b", type=Path, default=None, help="Pre-generated outputs dir for Prompt B")
    args = parser.parse_args()

    holdout_path = args.holdout or Path(f"evals/holdout/{args.agent}_holdout_v1.jsonl")
    checksum_path = args.checksum or Path(f"evals/holdout/{args.agent}_holdout_v1.sha256")

    checksum = verify_holdout_checksum(holdout_path, checksum_path)
    cases = load_holdout(holdout_path)

    api_key = os.environ.get("LLM_API_KEY") or os.environ.get("OPENAI_API_KEY") or ""
    if not args.dry_run and (args.outputs_a is None or args.outputs_b is None) and not api_key:
        raise SystemExit("Missing LLM_API_KEY or OPENAI_API_KEY (or use --dry-run / --outputs-a & --outputs-b).")

    run_id = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S") + f"_{args.agent}"
    run_dir = Path("evals/runs") / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    res_a = evaluate_variant(
        "prompt_a",
        args.agent,
        args.prompt_a,
        cases,
        run_dir,
        dry_run=args.dry_run,
        outputs_dir=args.outputs_a,
        model=args.model,
        base_url=args.base_url,
        api_key=api_key,
        temperature=args.temperature,
    )
    res_b = evaluate_variant(
        "prompt_b",
        args.agent,
        args.prompt_b,
        cases,
        run_dir,
        dry_run=args.dry_run,
        outputs_dir=args.outputs_b,
        model=args.model,
        base_url=args.base_url,
        api_key=api_key,
        temperature=args.temperature,
    )

    sum_a = summarize(res_a)
    sum_b = summarize(res_b)

    summary_json = {
        "run_id": run_id,
        "agent": args.agent,
        "holdout": str(holdout_path),
        "holdout_sha256": checksum,
        "model": args.model,
        "temperature": args.temperature,
        "prompt_a": {"path": str(args.prompt_a), **sum_a},
        "prompt_b": {"path": str(args.prompt_b), **sum_b},
    }
    (run_dir / "summary.json").write_text(json.dumps(summary_json, indent=2, ensure_ascii=False), encoding="utf-8")

    report_path = run_dir / "report.md"
    write_markdown_report(
        report_path,
        holdout_path=holdout_path,
        checksum=checksum,
        prompt_a=args.prompt_a,
        prompt_b=args.prompt_b,
        sum_a=sum_a,
        sum_b=sum_b,
        res_a=res_a,
        res_b=res_b,
        cases=cases,
    )

    print(f"Holdout verified (sha256: {checksum[:12]}...), {len(cases)} cases.")
    print(f"Prompt A: {sum_a['passed']}/{sum_a['total']} ({sum_a['pass_rate']*100:.1f}%)")
    print(f"Prompt B: {sum_b['passed']}/{sum_b['total']} ({sum_b['pass_rate']*100:.1f}%)")
    print(f"Report written to: {report_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
