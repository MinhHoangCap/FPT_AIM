"""Deterministic validators for all SDLC agents in `agents/`."""

from __future__ import annotations

import json
import re
from typing import Any, Callable

from ba_validator import ValidationResult, _parse_frontmatter, _strip_outer_markdown_fence, validate_ba_output

JSON_AGENT_DEV_REQUIRED_KEYS = (
    "agent",
    "status",
    "changed_files",
    "build_check",
    "fixed_bug_ids",
    "notes",
)


def _extract_json_object(raw_output: str) -> dict[str, Any] | None:
    text = _strip_outer_markdown_fence(raw_output)
    try:
        parsed = json.loads(text)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            return None
        try:
            parsed = json.loads(match.group(0))
            return parsed if isinstance(parsed, dict) else None
        except json.JSONDecodeError:
            return None


def validate_sa_output(raw_output: str, expected: dict[str, Any] | None = None) -> ValidationResult:
    """Validate SA output (`02_architecture.md`, `02_schema.sql`, `02_openapi.yaml`)."""
    expected = expected or {}
    checks: dict[str, bool] = {}
    errors: list[str] = []

    has_arch = bool(re.search(r"(?:02_architecture\.md|#\s*Kiến trúc)", raw_output, re.IGNORECASE))
    sql_blocks = re.findall(r"```sql\s*\n(.*?)```", raw_output, re.DOTALL | re.IGNORECASE)
    yaml_blocks = re.findall(r"```ya?ml\s*\n(.*?)```", raw_output, re.DOTALL | re.IGNORECASE)

    checks["has_architecture_section"] = has_arch
    if not has_arch:
        errors.append("Missing architecture description (`02_architecture.md`).")

    sql_text = "\n".join(sql_blocks)
    has_sql = bool(re.search(r"\bCREATE\s+TABLE\b", sql_text, re.IGNORECASE))
    has_pk = bool(re.search(r"\bPRIMARY\s+KEY\b", sql_text, re.IGNORECASE))
    checks["has_valid_sql_schema"] = has_sql and has_pk
    if not (has_sql and has_pk):
        errors.append("Missing `CREATE TABLE` with `PRIMARY KEY` in SQL block.")

    yaml_text = "\n".join(yaml_blocks)
    has_openapi = bool(re.search(r"openapi:\s*['\"]?3\.0\.3['\"]?", yaml_text))
    has_paths = bool(re.search(r"^paths:\s*$", yaml_text, re.MULTILINE))
    has_responses = bool(re.search(r"responses:\s*", yaml_text))
    checks["has_openapi_303"] = has_openapi and has_paths and has_responses
    if not checks["has_openapi_303"]:
        errors.append("Missing OpenAPI `3.0.3`, `paths:`, or `responses:` in YAML block.")

    if expected.get("require_error_codes"):
        has_err = bool(re.search(r"errorCode|['\"]4\d\d['\"]", yaml_text))
        checks["has_error_responses"] = has_err
        if not has_err:
            errors.append("Missing 4xx error responses / errorCode in OpenAPI spec.")

    return ValidationResult(passed=all(checks.values()), checks=checks, errors=errors)


def _validate_dev_output(
    raw_output: str, expected: dict[str, Any] | None, *, agent_name: str, allowed_prefix: str
) -> ValidationResult:
    expected = expected or {}
    checks: dict[str, bool] = {}
    errors: list[str] = []

    data = _extract_json_object(raw_output)
    if data is None:
        return ValidationResult(passed=False, checks={"valid_json": False}, errors=["Output is not valid JSON."])
    checks["valid_json"] = True

    missing = [k for k in JSON_AGENT_DEV_REQUIRED_KEYS if k not in data]
    checks["required_keys_present"] = len(missing) == 0
    if missing:
        errors.append(f"Missing keys: {missing}")

    checks["agent_match"] = data.get("agent") == agent_name
    if not checks["agent_match"]:
        errors.append(f"Expected agent={agent_name!r}, got {data.get('agent')!r}.")

    status = data.get("status")
    checks["valid_status"] = status in {"READY", "BLOCKED"}
    checks["valid_build_check"] = data.get("build_check") in {"PASS", "FAIL"}

    changed_files = data.get("changed_files", [])
    scope_ok = isinstance(changed_files, list) and all(
        isinstance(p, str) and p.startswith(allowed_prefix) for p in changed_files
    )
    checks["files_within_scope"] = scope_ok
    if not scope_ok:
        errors.append(f"All changed_files must start with {allowed_prefix!r}.")

    if "status" in expected:
        checks["expected_status_match"] = status == expected["status"]
        if not checks["expected_status_match"]:
            errors.append(f"Expected status {expected['status']!r}, got {status!r}.")

    if "fixed_bug_id" in expected:
        fixed = data.get("fixed_bug_ids", [])
        checks["fixed_bug_recorded"] = isinstance(fixed, list) and expected["fixed_bug_id"] in fixed
        if not checks["fixed_bug_recorded"]:
            errors.append(f"Expected {expected['fixed_bug_id']!r} in fixed_bug_ids.")

    return ValidationResult(passed=all(checks.values()), checks=checks, errors=errors, parsed_status=status)


def validate_dev_be_output(raw_output: str, expected: dict[str, Any] | None = None) -> ValidationResult:
    """Validate DEV_BE JSON handoff report."""
    return _validate_dev_output(raw_output, expected, agent_name="DEV_BE", allowed_prefix="workspace/backend/")


def validate_dev_fe_output(raw_output: str, expected: dict[str, Any] | None = None) -> ValidationResult:
    """Validate DEV_FE JSON handoff report."""
    return _validate_dev_output(raw_output, expected, agent_name="DEV_FE", allowed_prefix="workspace/frontend/")


def validate_security_output(raw_output: str, expected: dict[str, Any] | None = None) -> ValidationResult:
    """Validate Security Engineer `03_security_review.md` output."""
    expected = expected or {}
    checks: dict[str, bool] = {}
    errors: list[str] = []

    text = _strip_outer_markdown_fence(raw_output)
    fm_parsed = _parse_frontmatter(text)
    if fm_parsed is None:
        return ValidationResult(
            passed=False, checks={"frontmatter_valid": False}, errors=["Missing YAML frontmatter."]
        )

    fm, body = fm_parsed
    decision = fm.get("decision")
    try:
        crit = int(fm.get("critical_count", -1))
        high = int(fm.get("high_count", -1))
    except ValueError:
        crit, high = -1, -1

    fm_ok = bool(fm.get("feature_id")) and decision in {"PASS", "FAIL"} and crit >= 0 and high >= 0
    checks["frontmatter_valid"] = fm_ok
    if not fm_ok:
        errors.append("Invalid or incomplete frontmatter (`feature_id`, `decision`, `critical_count`, `high_count`).")

    expected_decision = "FAIL" if (crit + high) >= 1 else "PASS"
    checks["decision_consistent_with_counts"] = decision == expected_decision
    if not checks["decision_consistent_with_counts"]:
        errors.append(f"Decision {decision!r} inconsistent with critical={crit}, high={high}.")

    has_sections = bool(re.search(r"^#\s*1\.\s*Tóm tắt đánh giá", body, re.MULTILINE)) and bool(
        re.search(r"^#\s*2\.\s*Danh sách phát hiện", body, re.MULTILINE)
    )
    checks["sections_complete"] = has_sections
    if not has_sections:
        errors.append("Missing required sections `# 1. Tóm tắt đánh giá` or `# 2. Danh sách phát hiện`.")

    if "decision" in expected:
        checks["expected_decision_match"] = decision == expected["decision"]
        if not checks["expected_decision_match"]:
            errors.append(f"Expected decision {expected['decision']!r}, got {decision!r}.")

    if "assigned_to" in expected:
        has_assignee = expected["assigned_to"] in body
        checks["expected_assignee_present"] = has_assignee
        if not has_assignee:
            errors.append(f"Expected finding assigned to {expected['assigned_to']!r}.")

    return ValidationResult(passed=all(checks.values()), checks=checks, errors=errors, parsed_status=decision)


def validate_qa_output(raw_output: str, expected: dict[str, Any] | None = None) -> ValidationResult:
    """Validate QA Engineer `04_test_plan.md` + test code output."""
    expected = expected or {}
    checks: dict[str, bool] = {}
    errors: list[str] = []

    has_table = bool(re.search(r"\|\s*TC_ID\s*\|\s*AC_Ref\s*\|", raw_output))
    has_tc_row = bool(re.search(r"\|\s*TC-\d+\s*\|\s*AC-\d+\.\d+\s*\|", raw_output))
    checks["has_test_plan_table"] = has_table and has_tc_row
    if not checks["has_test_plan_table"]:
        errors.append("Missing `04_test_plan.md` table with `TC_ID` and `AC_Ref`.")

    has_test_code = bool(re.search(r"```(?:python|py|ts|typescript|js|javascript)\s*\n.*?\bdef\s+test_|test\(", raw_output, re.DOTALL))
    has_ac_ref = bool(re.search(r"ac_ref:\s*AC-\d+\.\d+", raw_output))
    has_asserts = bool(re.search(r"\bassert\b|expect\(", raw_output))
    checks["has_automated_test_with_ac_ref"] = has_test_code and has_ac_ref and has_asserts
    if not checks["has_automated_test_with_ac_ref"]:
        errors.append("Missing automated test code with `ac_ref: AC-XX.Y` and assertions.")

    if "ac_ref" in expected:
        checks["expected_ac_ref_covered"] = expected["ac_ref"] in raw_output
        if not checks["expected_ac_ref_covered"]:
            errors.append(f"Expected {expected['ac_ref']!r} to be covered.")

    return ValidationResult(passed=all(checks.values()), checks=checks, errors=errors)


def validate_qc_output(raw_output: str, expected: dict[str, Any] | None = None) -> ValidationResult:
    """Validate QC Engineer `05_bug_report.json` output."""
    expected = expected or {}
    checks: dict[str, bool] = {}
    errors: list[str] = []

    data = _extract_json_object(raw_output)
    if data is None:
        return ValidationResult(passed=False, checks={"valid_json": False}, errors=["Output is not valid JSON."])
    checks["valid_json"] = True

    req_keys = ("feature_id", "run_id", "decision", "summary", "bugs")
    missing = [k for k in req_keys if k not in data]
    checks["required_keys_present"] = len(missing) == 0
    if missing:
        errors.append(f"Missing keys: {missing}")

    decision = data.get("decision")
    summary = data.get("summary", {})
    bugs = data.get("bugs", [])

    total = summary.get("total_tests", -1) if isinstance(summary, dict) else -1
    passed_cnt = summary.get("passed", -1) if isinstance(summary, dict) else -1
    failed_cnt = summary.get("failed", -1) if isinstance(summary, dict) else -1
    checks["summary_math_valid"] = (
        isinstance(total, int)
        and isinstance(passed_cnt, int)
        and isinstance(failed_cnt, int)
        and total >= 0
        and (passed_cnt + failed_cnt == total)
    )
    if not checks["summary_math_valid"]:
        errors.append("Invalid summary counts (`passed + failed != total_tests`).")

    bugs_valid = isinstance(bugs, list)
    has_blocking = False
    if bugs_valid:
        for b in bugs:
            if not isinstance(b, dict):
                bugs_valid = False
                break
            if b.get("severity") not in {"CRITICAL", "HIGH", "MEDIUM", "LOW"}:
                bugs_valid = False
            if b.get("assigned_to") not in {"DEV_BE", "DEV_FE", "QA"}:
                bugs_valid = False
            if not b.get("evidence_log"):
                bugs_valid = False
            if b.get("severity") in {"CRITICAL", "HIGH"}:
                has_blocking = True
    checks["bugs_schema_valid"] = bugs_valid
    if not bugs_valid:
        errors.append("One or more bug entries have invalid severity, assigned_to, or missing evidence_log.")

    expected_dec = "FAIL" if has_blocking else "PASS"
    checks["decision_consistent_with_severity"] = decision == expected_dec
    if not checks["decision_consistent_with_severity"]:
        errors.append(f"Decision {decision!r} inconsistent with blocking bugs={has_blocking}.")

    if "decision" in expected:
        checks["expected_decision_match"] = decision == expected["decision"]
        if not checks["expected_decision_match"]:
            errors.append(f"Expected decision {expected['decision']!r}, got {decision!r}.")

    if "assigned_to" in expected:
        checks["expected_assignee_match"] = any(
            isinstance(b, dict) and b.get("assigned_to") == expected["assigned_to"] for b in bugs
        )
        if not checks["expected_assignee_match"]:
            errors.append(f"Expected at least one bug assigned to {expected['assigned_to']!r}.")

    return ValidationResult(passed=all(checks.values()), checks=checks, errors=errors, parsed_status=decision)


def validate_orchestrator_output(raw_output: str, expected: dict[str, Any] | None = None) -> ValidationResult:
    """Validate Orchestrator `00_state.json` output."""
    expected = expected or {}
    checks: dict[str, bool] = {}
    errors: list[str] = []

    data = _extract_json_object(raw_output)
    if data is None:
        return ValidationResult(passed=False, checks={"valid_json": False}, errors=["Output is not valid JSON."])
    checks["valid_json"] = True

    req_keys = (
        "feature_id",
        "current_stage",
        "next_agents",
        "retry_count",
        "decision_reason",
        "requires_human_approval",
    )
    missing = [k for k in req_keys if k not in data]
    checks["required_keys_present"] = len(missing) == 0
    if missing:
        errors.append(f"Missing keys: {missing}")

    valid_stages = {
        "BA",
        "SA",
        "DEV_PARALLEL",
        "SECURITY",
        "QA",
        "QC",
        "HUMAN_GATE",
        "DONE",
        "ESCALATE_TO_HUMAN",
    }
    stage = data.get("current_stage")
    checks["valid_stage"] = stage in valid_stages
    checks["valid_types"] = (
        isinstance(data.get("next_agents"), list)
        and isinstance(data.get("retry_count"), int)
        and isinstance(data.get("requires_human_approval"), bool)
    )

    if "current_stage" in expected:
        checks["expected_stage_match"] = stage == expected["current_stage"]
        if not checks["expected_stage_match"]:
            errors.append(f"Expected current_stage {expected['current_stage']!r}, got {stage!r}.")

    if "requires_human_approval" in expected:
        checks["expected_human_approval_match"] = (
            data.get("requires_human_approval") == expected["requires_human_approval"]
        )
        if not checks["expected_human_approval_match"]:
            errors.append(
                f"Expected requires_human_approval={expected['requires_human_approval']!r}."
            )

    if "retry_count" in expected:
        checks["expected_retry_count_match"] = data.get("retry_count") == expected["retry_count"]
        if not checks["expected_retry_count_match"]:
            errors.append(f"Expected retry_count={expected['retry_count']!r}, got {data.get('retry_count')!r}.")

    return ValidationResult(passed=all(checks.values()), checks=checks, errors=errors, parsed_status=stage)


VALIDATORS: dict[str, Callable[[str, dict[str, Any] | None], ValidationResult]] = {
    "ba": validate_ba_output,
    "sa": validate_sa_output,
    "dev_be": validate_dev_be_output,
    "dev_fe": validate_dev_fe_output,
    "security": validate_security_output,
    "qa": validate_qa_output,
    "qc": validate_qc_output,
    "orchestrator": validate_orchestrator_output,
}
