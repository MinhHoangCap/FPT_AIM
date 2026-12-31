"""Evaluate newly created Agent Skills: anatomy, trigger accuracy, and baseline vs with-skill."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

SKILLS_EVAL_DIR = Path(__file__).resolve().parent
EVALS_DIR = SKILLS_EVAL_DIR.parent
ROOT_DIR = EVALS_DIR.parent
SKILLS_DIR = ROOT_DIR / ".agents" / "skills"

sys.path.insert(0, str(EVALS_DIR))
from agent_validators import VALIDATORS  # noqa: E402
from ba_validator import ValidationResult  # noqa: E402
from compare_prompts import call_openai_compatible  # noqa: E402

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "in", "into",
    "is", "it", "of", "on", "or", "per", "the", "to", "use", "when", "with",
    "all", "any", "new", "two", "only", "that", "this", "which", "both",
}

REF_PATH_PATTERN = re.compile(r"\b((?:evals|agents)/[\w./-]+)")


@dataclass
class SkillMeta:
    """Parsed metadata and content for one Agent Skill."""

    name: str
    description: str
    disable_model_invocation: bool
    body: str
    path: Path


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    """Load non-empty JSONL lines from disk."""
    items: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                items.append(json.loads(stripped))
            except json.JSONDecodeError as exc:
                raise SystemExit(f"Invalid JSON on line {line_no} of {path}: {exc}") from exc
    return items


def parse_skill_file(skill_md: Path) -> tuple[SkillMeta | None, list[str]]:
    """Parse SKILL.md frontmatter and verify anatomy and referenced repo files."""
    errors: list[str] = []
    raw = skill_md.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.DOTALL)
    if not match:
        return None, ["Missing or malformed YAML frontmatter (`--- ... ---`)."]

    try:
        fm = yaml.safe_load(match.group(1))
    except yaml.YAMLError as exc:
        return None, [f"Invalid YAML frontmatter: {exc}"]

    if not isinstance(fm, dict):
        return None, ["Frontmatter must be a YAML mapping."]

    name = str(fm.get("name", "")).strip()
    desc = str(fm.get("description", "")).strip()
    disable_auto = bool(fm.get("disable-model-invocation", False))
    body = match.group(2).strip()

    if name != skill_md.parent.name:
        errors.append(f"Frontmatter name {name!r} != directory {skill_md.parent.name!r}.")
    if len(desc) < 30:
        errors.append(f"Description too short ({len(desc)} chars); needs >= 30 chars.")
    if not body:
        errors.append("Skill body is empty.")

    # Verify concrete referenced paths in evals/ or agents/ exist (skip <placeholder> templates)
    for ref in sorted(set(REF_PATH_PATTERN.findall(raw))):
        if "<" in ref or ">" in ref or "*" in ref or ref.endswith("/"):
            continue
        target = ROOT_DIR / ref
        if not target.exists():
            errors.append(f"Referenced path does not exist: {ref}")

    meta = SkillMeta(
        name=name,
        description=desc,
        disable_model_invocation=disable_auto,
        body=body,
        path=skill_md,
    )
    return meta, errors


def load_all_skills() -> tuple[dict[str, SkillMeta], dict[str, list[str]]]:
    """Load and validate all skills under `.agents/skills/`."""
    skills: dict[str, SkillMeta] = {}
    anatomy_errors: dict[str, list[str]] = {}
    for skill_dir in sorted(SKILLS_DIR.iterdir()):
        if not skill_dir.is_dir():
            continue
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            anatomy_errors[skill_dir.name] = ["Missing SKILL.md"]
            continue
        meta, errs = parse_skill_file(skill_md)
        if meta:
            skills[meta.name] = meta
        anatomy_errors[skill_dir.name] = errs
    return skills, anatomy_errors


def _tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9.-]+", text.lower())
    return [t for t in tokens if len(t) > 1 and t not in STOPWORDS]


def _build_idf(skills: dict[str, SkillMeta]) -> tuple[dict[str, Counter[str]], dict[str, float]]:
    doc_tokens: dict[str, Counter[str]] = {}
    df: Counter[str] = Counter()
    for name, meta in skills.items():
        # Weight description and skill name higher than body
        text = f"{meta.name.replace('-', ' ')} {meta.description} {meta.description}"
        toks = _tokenize(text)
        counts = Counter(toks)
        doc_tokens[name] = counts
        for tok in counts:
            df[tok] += 1
    n_docs = max(len(skills), 1)
    idf = {tok: math.log((n_docs + 1) / (freq + 1)) + 1.0 for tok, freq in df.items()}
    return doc_tokens, idf


def score_skill_trigger_offline(
    prompt: str,
    target_skill: str,
    skills: dict[str, SkillMeta],
    doc_tokens: dict[str, Counter[str]],
    idf: dict[str, float],
) -> tuple[bool, str, float]:
    """Classify whether `prompt` triggers `target_skill` over competing skills."""
    q_tokens = _tokenize(prompt)
    if not q_tokens:
        return False, "NONE", 0.0

    scores: dict[str, float] = {}
    for name, counts in doc_tokens.items():
        score = sum(idf.get(tok, 1.0) * (1.0 + math.log(counts[tok])) for tok in q_tokens if tok in counts)
        # Normalize lightly by query length
        scores[name] = score / math.sqrt(len(q_tokens))

    best_skill, best_score = max(scores.items(), key=lambda kv: kv[1])
    triggered = best_skill == target_skill and best_score >= 1.2
    return triggered, best_skill, round(best_score, 3)


def score_skill_trigger_live(
    prompt: str,
    target_skill: str,
    skills: dict[str, SkillMeta],
    *,
    model: str,
    base_url: str,
    api_key: str,
) -> tuple[bool, str, float]:
    """Use an LLM router to decide which skill (if any) should trigger for `prompt`."""
    catalog = "\n".join(f"- {s.name}: {s.description}" for s in skills.values())
    sys_prompt = (
        "You are a skill router. Given the available skills below, return ONLY the exact "
        "skill name that best matches the user request, or NONE if no skill applies.\n\n"
        f"{catalog}"
    )
    reply = call_openai_compatible(
        sys_prompt, prompt, model=model, base_url=base_url, api_key=api_key, temperature=0.0
    ).strip()
    matched = next((name for name in skills if name in reply), "NONE")
    return matched == target_skill, matched, 1.0 if matched == target_skill else 0.0


def validate_skill_command(raw_output: str, expected: dict[str, Any]) -> ValidationResult:
    """Validate CLI/tool usage outputs for tooling skills not in `VALIDATORS`."""
    required = expected.get("required_substrings", [])
    missing = [sub for sub in required if sub not in raw_output]
    checks = {f"has_{sub}": (sub not in missing) for sub in required}
    errors = [f"Missing required command/reference token: {sub!r}" for sub in missing]
    return ValidationResult(passed=len(missing) == 0, checks=checks, errors=errors)


def run_validation(validator_name: str, raw_output: str, expected: dict[str, Any]) -> ValidationResult:
    """Dispatch output validation to agent_validators or skill_command validator."""
    if validator_name == "skill_command":
        return validate_skill_command(raw_output, expected)
    validator = VALIDATORS[validator_name]
    return validator(raw_output, expected)


def evaluate_triggers(
    cases: list[dict[str, Any]],
    skills: dict[str, SkillMeta],
    *,
    mode: str,
    model: str,
    base_url: str,
    api_key: str,
) -> dict[str, Any]:
    """Run should-trigger and should-not-trigger evaluation across all skills."""
    doc_tokens, idf = _build_idf(skills)
    results: list[dict[str, Any]] = []
    tp = fp = tn = fn = 0

    for case in cases:
        skill = case["skill"]
        expected_trigger = bool(case["should_trigger"])
        if mode == "live":
            actual_trigger, chosen, score = score_skill_trigger_live(
                case["prompt"], skill, skills, model=model, base_url=base_url, api_key=api_key
            )
        else:
            actual_trigger, chosen, score = score_skill_trigger_offline(
                case["prompt"], skill, skills, doc_tokens, idf
            )

        if expected_trigger and actual_trigger:
            tp += 1
        elif not expected_trigger and actual_trigger:
            fp += 1
        elif not expected_trigger and not actual_trigger:
            tn += 1
        else:
            fn += 1

        results.append({
            "id": case["id"],
            "skill": skill,
            "should_trigger": expected_trigger,
            "actual_trigger": actual_trigger,
            "chosen_skill": chosen,
            "score": score,
            "correct": actual_trigger == expected_trigger,
        })

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    accuracy = (tp + tn) / len(cases) if cases else 0.0

    return {
        "total": len(cases),
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "accuracy": round(accuracy, 4),
        "cases": results,
    }


def evaluate_baseline_vs_skill(
    cases: list[dict[str, Any]],
    skills: dict[str, SkillMeta],
    *,
    mode: str,
    model: str,
    base_url: str,
    api_key: str,
) -> dict[str, Any]:
    """Compare task pass rates without skill (baseline) vs with skill."""
    results: list[dict[str, Any]] = []
    base_pass = 0
    skill_pass = 0

    for case in cases:
        skill_name = case["skill"]
        expected = case.get("expected", {})
        validator_name = case["validator"]

        if mode == "live":
            base_out = call_openai_compatible(
                "You are a software engineering assistant. Complete the task concisely.",
                case["prompt"],
                model=model,
                base_url=base_url,
                api_key=api_key,
                temperature=0.0,
            )
            skill_meta = skills[skill_name]
            with_out = call_openai_compatible(
                f"You are a software engineering assistant.\n\nFollow this skill strictly:\n{skill_meta.body}",
                case["prompt"],
                model=model,
                base_url=base_url,
                api_key=api_key,
                temperature=0.0,
            )
        else:
            base_out = case["baseline_output"]
            with_out = case["with_skill_output"]

        base_res = run_validation(validator_name, base_out, expected)
        skill_res = run_validation(validator_name, with_out, expected)

        if base_res.passed:
            base_pass += 1
        if skill_res.passed:
            skill_pass += 1

        results.append({
            "id": case["id"],
            "skill": skill_name,
            "validator": validator_name,
            "baseline_passed": base_res.passed,
            "baseline_errors": base_res.errors,
            "with_skill_passed": skill_res.passed,
            "with_skill_errors": skill_res.errors,
        })

    total = len(cases)
    base_rate = (base_pass / total * 100.0) if total else 0.0
    skill_rate = (skill_pass / total * 100.0) if total else 0.0

    return {
        "total": total,
        "baseline_passed": base_pass,
        "baseline_rate_pct": round(base_rate, 1),
        "with_skill_passed": skill_pass,
        "with_skill_rate_pct": round(skill_rate, 1),
        "delta_pct": round(skill_rate - base_rate, 1),
        "cases": results,
    }


def write_report(
    out_dir: Path,
    mode: str,
    anatomy_errors: dict[str, list[str]],
    trigger_summary: dict[str, Any],
    baseline_summary: dict[str, Any],
) -> Path:
    """Write markdown report and JSON summary for the skill evaluation run."""
    out_dir.mkdir(parents=True, exist_ok=True)
    summary_payload = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "mode": mode,
        "anatomy_errors": anatomy_errors,
        "triggers": trigger_summary,
        "baseline_vs_skill": baseline_summary,
    }
    (out_dir / "summary.json").write_text(
        json.dumps(summary_payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    lines = [
        f"# Skill Evaluation Report ({mode})",
        "",
        "## 1. Skill Anatomy & Reference Integrity",
        f"- Total skills checked: **{len(anatomy_errors)}**",
        f"- Skills with 0 errors: **{sum(1 for e in anatomy_errors.values() if not e)}/{len(anatomy_errors)}**",
        "",
        "## 2. Baseline (No Skill) vs With Skill Comparison",
        f"- Baseline pass rate: **{baseline_summary['baseline_passed']}/{baseline_summary['total']} ({baseline_summary['baseline_rate_pct']}%)**",
        f"- With-skill pass rate: **{baseline_summary['with_skill_passed']}/{baseline_summary['total']} ({baseline_summary['with_skill_rate_pct']}%)**",
        f"- Improvement delta: **+{baseline_summary['delta_pct']}%**",
        "",
        "| Case ID | Skill | Baseline (No Skill) | With Skill | Baseline Failure Reason |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for c in baseline_summary["cases"]:
        b_status = "PASS" if c["baseline_passed"] else "FAIL"
        s_status = "PASS" if c["with_skill_passed"] else "FAIL"
        reason = "; ".join(c["baseline_errors"]) if c["baseline_errors"] else "-"
        lines.append(f"| {c['id']} | `{c['skill']}` | {b_status} | {s_status} | {reason} |")

    lines.extend([
        "",
        "## 3. Trigger Accuracy (Should-Trigger vs Should-Not-Trigger)",
        f"- Total trigger cases: **{trigger_summary['total']}** (TP={trigger_summary['tp']}, FP={trigger_summary['fp']}, TN={trigger_summary['tn']}, FN={trigger_summary['fn']})",
        f"- Accuracy: **{trigger_summary['accuracy'] * 100:.1f}%** | Precision: **{trigger_summary['precision'] * 100:.1f}%** | Recall: **{trigger_summary['recall'] * 100:.1f}%** | F1: **{trigger_summary['f1'] * 100:.1f}%**",
        "",
        "| Case ID | Skill | Should Trigger | Actual | Chosen Skill | Score | Result |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ])
    for t in trigger_summary["cases"]:
        res_str = "PASS" if t["correct"] else "FAIL"
        lines.append(
            f"| {t['id']} | `{t['skill']}` | {t['should_trigger']} | {t['actual_trigger']} | `{t['chosen_skill']}` | {t['score']} | {res_str} |"
        )

    report_path = out_dir / "report.md"
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate Agent Skills (anatomy, triggers, baseline vs skill).")
    parser.add_argument("--mode", choices=("simulated", "live"), default="simulated")
    parser.add_argument("--model", default="gpt-4o-mini")
    parser.add_argument("--trigger-cases", type=Path, default=SKILLS_EVAL_DIR / "trigger_cases.jsonl")
    parser.add_argument("--baseline-cases", type=Path, default=SKILLS_EVAL_DIR / "baseline_cases.jsonl")
    args = parser.parse_args()

    api_key = os.environ.get("LLM_API_KEY", "")
    base_url = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1")
    if args.mode == "live" and not api_key:
        raise SystemExit("LLM_API_KEY environment variable is required for --mode live.")

    skills, anatomy_errors = load_all_skills()
    trigger_cases = load_jsonl(args.trigger_cases)
    baseline_cases = load_jsonl(args.baseline_cases)

    trigger_summary = evaluate_triggers(
        trigger_cases, skills, mode=args.mode, model=args.model, base_url=base_url, api_key=api_key
    )
    baseline_summary = evaluate_baseline_vs_skill(
        baseline_cases, skills, mode=args.mode, model=args.model, base_url=base_url, api_key=api_key
    )

    out_dir = SKILLS_EVAL_DIR / "runs" / args.mode
    report_path = write_report(out_dir, args.mode, anatomy_errors, trigger_summary, baseline_summary)

    print(
        f"[{args.mode}] Skills={len(skills)}, "
        f"Baseline={baseline_summary['baseline_passed']}/{baseline_summary['total']} ({baseline_summary['baseline_rate_pct']}%), "
        f"WithSkill={baseline_summary['with_skill_passed']}/{baseline_summary['total']} ({baseline_summary['with_skill_rate_pct']}%), "
        f"TriggerAcc={trigger_summary['accuracy'] * 100:.1f}%, "
        f"Report: {report_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
