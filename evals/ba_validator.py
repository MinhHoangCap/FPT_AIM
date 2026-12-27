"""Deterministic validator for BA Agent outputs (01_prd.md)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

REQUIRED_FRONTMATTER_KEYS = (
    "feature_id",
    "title",
    "status",
    "priority",
    "dependencies",
)
VALID_STATUSES = {"DRAFT", "NEEDS_CLARIFICATION", "APPROVED"}
VALID_PRIORITIES = {"HIGH", "MEDIUM", "LOW"}

REQUIRED_SECTIONS = (
    r"^#\s*1\.\s*Mục tiêu nghiệp vụ",
    r"^#\s*2\.\s*User Stories\s*&\s*Acceptance Criteria",
    r"^#\s*3\.\s*Ngoài phạm vi",
    r"^#\s*4\.\s*Open Questions",
)

FORBIDDEN_TECH_PATTERNS = (
    (r"\bCREATE\s+TABLE\b", "SQL DDL (CREATE TABLE)"),
    (r"\bSELECT\s+.+\s+FROM\b", "SQL query (SELECT ... FROM)"),
    (r"\bINSERT\s+INTO\b", "SQL DML (INSERT INTO)"),
    (r"\b(?:GET|POST|PUT|PATCH|DELETE)\s+/[\w\-/{}]+", "HTTP API endpoint"),
    (r"(?<!\w)/api/v?\d*/[\w\-/{}]+", "API path (/api/...)"),
    (r"```(?:sql|python|py|js|javascript|ts|typescript|java|go)\b", "Code block"),
)


@dataclass
class ValidationResult:
    """Result of validating one BA output against PRD rules and holdout expectations."""

    passed: bool
    checks: dict[str, bool] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    parsed_status: str | None = None
    user_story_count: int = 0
    ac_count: int = 0
    open_question_count: int = 0


def _strip_outer_markdown_fence(text: str) -> str:
    stripped = text.strip()
    match = re.match(r"^```(?:markdown|md)?\s*\n(.*?)\n```\s*$", stripped, re.DOTALL)
    return match.group(1).strip() if match else stripped


def _parse_frontmatter(text: str) -> tuple[dict[str, str], str] | None:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.DOTALL)
    if not match:
        return None
    raw_yaml, body = match.group(1), match.group(2)
    data: dict[str, str] = {}
    for line in raw_yaml.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, val = line.split(":", 1)
        val = val.split("#", 1)[0].strip().strip('"').strip("'")
        data[key.strip()] = val
    return data, body


def _count_open_questions(body: str) -> int:
    match = re.search(r"^#\s*4\.\s*Open Questions.*?\n(.*)$", body, re.MULTILINE | re.DOTALL)
    if not match:
        return 0
    section = match.group(1).strip()
    if not section or re.match(r"^(?:Không có\.?|None\.?|-)$", section, re.IGNORECASE):
        return 0
    numbered = re.findall(r"^(?:\d+\.|[-*])\s+.+", section, re.MULTILINE)
    return len(numbered)


def validate_ba_output(raw_output: str, expected: dict[str, Any] | None = None) -> ValidationResult:
    """Validate a BA agent markdown output against `ba_agent.md` constraints."""
    expected = expected or {}
    text = _strip_outer_markdown_fence(raw_output)
    checks: dict[str, bool] = {}
    errors: list[str] = []

    # 1. Frontmatter check
    fm_parsed = _parse_frontmatter(text)
    if fm_parsed is None:
        checks["frontmatter_valid"] = False
        errors.append("Missing or malformed YAML frontmatter (`--- ... ---`).")
        return ValidationResult(passed=False, checks=checks, errors=errors)

    fm, body = fm_parsed
    missing_keys = [k for k in REQUIRED_FRONTMATTER_KEYS if k not in fm or fm[k] == ""]
    status = fm.get("status")
    priority = fm.get("priority")
    fm_ok = (
        not missing_keys
        and status in VALID_STATUSES
        and priority in VALID_PRIORITIES
    )
    checks["frontmatter_valid"] = fm_ok
    if missing_keys:
        errors.append(f"Missing frontmatter keys: {missing_keys}")
    if status not in VALID_STATUSES:
        errors.append(f"Invalid status: {status!r}")
    if priority not in VALID_PRIORITIES:
        errors.append(f"Invalid priority: {priority!r}")

    # 2. Required sections
    missing_sections = [
        pat for pat in REQUIRED_SECTIONS if not re.search(pat, body, re.MULTILINE)
    ]
    checks["sections_complete"] = len(missing_sections) == 0
    if missing_sections:
        errors.append(f"Missing required sections: {len(missing_sections)}")

    # 3. Technical leak check (must NOT design SQL/API/code)
    leaks = [
        label
        for pattern, label in FORBIDDEN_TECH_PATTERNS
        if re.search(pattern, body, re.IGNORECASE)
    ]
    checks["no_technical_leak"] = len(leaks) == 0
    if leaks:
        errors.append(f"Technical implementation leak detected: {', '.join(leaks)}")

    # 4. Status-specific checks
    oq_count = _count_open_questions(body)
    us_matches = list(re.finditer(r"^##\s+US-\d+.*$", body, re.MULTILINE))
    ac_matches = list(
        re.finditer(r"^\s*-\s+\*\*(AC-\d+\.\d+)[^*]*\*\*\s*(.+)$", body, re.MULTILINE)
    )

    if status == "NEEDS_CLARIFICATION":
        oq_ok = 1 <= oq_count <= expected.get("max_open_questions", 3)
        checks["clarification_questions_valid"] = oq_ok
        if not oq_ok:
            errors.append(
                f"NEEDS_CLARIFICATION requires 1..3 open questions, found {oq_count}."
            )
    else:
        # DRAFT or APPROVED must have User Stories, Given-When-Then ACs, >=2 Edge Cases per US
        us_ok = len(us_matches) >= expected.get("min_user_stories", 1)
        checks["has_user_stories"] = us_ok
        if not us_ok:
            errors.append(f"Expected >= 1 User Story (`## US-XX`), found {len(us_matches)}.")

        ac_ids: list[str] = []
        gwt_ok = len(ac_matches) > 0
        for m in ac_matches:
            ac_id, ac_text = m.group(1), m.group(2)
            ac_ids.append(ac_id)
            if not (
                re.search(r"\bGiven\b", ac_text, re.IGNORECASE)
                and re.search(r"\bWhen\b", ac_text, re.IGNORECASE)
                and re.search(r"\bThen\b", ac_text, re.IGNORECASE)
            ):
                gwt_ok = False
                errors.append(f"{ac_id} is missing Given/When/Then structure.")

        unique_ids = len(ac_ids) == len(set(ac_ids))
        if not unique_ids:
            errors.append("Duplicate AC IDs detected.")
        checks["ac_gwt_and_unique"] = gwt_ok and unique_ids

        # Check >= 2 Edge Cases per US
        edge_ok = len(us_matches) > 0
        for idx, us_m in enumerate(us_matches):
            start = us_m.end()
            end = us_matches[idx + 1].start() if idx + 1 < len(us_matches) else len(body)
            us_block = body[start:end]
            edge_count = len(re.findall(r"Edge\s*case", us_block, re.IGNORECASE))
            if edge_count < 2:
                edge_ok = False
                errors.append(
                    f"User Story #{idx + 1} has {edge_count} edge case(s); requires >= 2."
                )
        checks["min_two_edge_cases_per_us"] = edge_ok

    # 5. Expected status match (if specified in holdout)
    if "status" in expected:
        status_match = status == expected["status"]
        checks["expected_status_match"] = status_match
        if not status_match:
            errors.append(f"Expected status {expected['status']!r}, got {status!r}.")

    passed = all(checks.values())
    return ValidationResult(
        passed=passed,
        checks=checks,
        errors=errors,
        parsed_status=status,
        user_story_count=len(us_matches),
        ac_count=len(ac_matches),
        open_question_count=oq_count,
    )
