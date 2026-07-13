from __future__ import annotations

import os
import re

from leetcode_tools import get_leetcode_menu


def _clean(value: str | None) -> str:
    return (value or "").strip()


def _extract_repo_names(repo_inventory: str) -> list[str]:
    names: list[str] = []
    patterns = [
        r"`([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)`",
        r"full_name['\"]?\s*[:=]\s*['\"]([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)['\"]",
    ]
    for pattern in patterns:
        for match in re.findall(pattern, repo_inventory or ""):
            if match not in names:
                names.append(match)
    return names


def _detect_signals(repo_inventory: str) -> dict[str, bool]:
    text = (repo_inventory or "").lower()
    return {
        "python": "python" in text or ".py" in text,
        "sql": "sql" in text,
        "pandas": "pandas" in text,
        "flask": "flask" in text,
        "api": "api" in text,
        "dashboard": "dashboard" in text,
        "data": "data" in text or "csv" in text or "dataset" in text,
    }


def _role_label(career_target: str) -> str:
    return career_target or "unspecified role"


def _build_linkedin_section(career_target: str, signals: dict[str, bool]) -> str:
    observed = []
    if signals["python"]:
        observed.append("GitHub evidence suggests some Python work.")
    if signals["sql"]:
        observed.append("GitHub evidence suggests some SQL-related work.")
    if signals["data"]:
        observed.append("GitHub evidence suggests some data-related work.")
    if not observed:
        observed_text = "Observed evidence: not enough evidence."
    else:
        observed_text = "Observed evidence: " + " ".join(observed)

    inference_lines = [
        f"Inference: For a {_role_label(career_target)} target, recruiters usually want a clear headline, role-specific about section, proof-backed featured work, and visible project outcomes.",
        "Inference: If your profile does not show measurable outcomes, tools used, and business context, recruiter response will be weaker.",
        "Inference: Posts should focus on short case-study style breakdowns, not generic motivation content.",
    ]

    return "\n".join(
        [
            "## LinkedIn recruiter review",
            observed_text,
            *inference_lines,
            "What to improve before applying:",
            "- Rewrite the headline around the target role and strongest tools.",
            "- Add 2-3 featured project links with business problem, dataset, method, and outcome.",
            "- Add one post per project explaining insight, method, and result.",
        ]
    )


def _build_leetcode_section(career_target: str, completed_ids: str | None) -> str:
    menu = get_leetcode_menu(completed_ids=completed_ids, career_target=career_target, max_recommendations=6)
    completed = ", ".join(str(problem_id) for problem_id in menu["completed_ids"]) or "none"
    lines = [
        "## LeetCode homework for the target role",
        f"Observed evidence: completed ids = {completed}.",
        f"Inference: {_role_label(career_target)} for data work should prioritize SQL and analytical query patterns first."
        if career_target.lower() == "data analyst"
        else f"Inference: problem priority is adapted to the target role `{_role_label(career_target)}`.",
        "Recommended next problems:",
    ]
    for problem in menu["recommendations"]:
        lines.append(f"- {problem['id']} {problem['title']} ({problem['difficulty']})")
    lines.append("7-day homework:")
    for index, problem in enumerate(menu["recommendations"][:5], start=1):
        lines.append(f"- Day {index}: solve {problem['id']} {problem['title']}")
    return "\n".join(lines)


def _build_github_section(career_target: str, repo_inventory: str, github_username: str) -> str:
    repo_names = _extract_repo_names(repo_inventory)
    signals = _detect_signals(repo_inventory)

    observed_lines = []
    if repo_names:
        observed_lines.append("Observed evidence: visible repositories include " + ", ".join(repo_names[:3]) + ".")
    else:
        observed_lines.append("Observed evidence: not enough evidence.")

    if signals["python"]:
        observed_lines.append("Observed evidence: Python-related files or mentions appear in the repo inventory.")
    if signals["sql"]:
        observed_lines.append("Observed evidence: SQL-related mentions appear in the repo inventory.")

    inference_lines = [
        f"Inference: For a {_role_label(career_target)} target, pinned repos should prove analysis quality, data cleaning, SQL, and communication of findings.",
        "Inference: Each pinned repo should have a README with dataset, business question, method, screenshots, and result summary.",
    ]

    strategy = [
        "GitHub profile cleanup plan:",
        "- Pin 3 role-relevant repositories only.",
        "- Rewrite README files to emphasize problem, dataset, method, and outcome.",
        "- Add screenshots, sample outputs, and clear setup steps.",
        "- Keep repo names simple and role-relevant.",
        "Project ideas for the target role:",
        "- Build one end-to-end analysis project with data cleaning, SQL queries, and dashboard output.",
        "- Build one business-case project with KPI tracking and recommendation summary.",
        "- Build one portfolio repo that indexes all projects with short recruiter-friendly summaries.",
    ]

    return "\n".join(["## GitHub portfolio strategy", *observed_lines, *inference_lines, *strategy])


def build_deterministic_career_report(
    github_username: str | None = None,
    *,
    career_target: str | None = None,
    linkedin_profile_url: str | None = None,
    leetcode_completed_ids: str | None = None,
    repo_inventory: str | None = None,
) -> str:
    """Build a constrained career report without inventing live-profile observations."""
    resolved_github = _clean(github_username) or _clean(os.getenv("GITHUB_USERNAME"))
    resolved_target = _clean(career_target) or _clean(os.getenv("CAREER_TARGET"))
    resolved_linkedin = _clean(linkedin_profile_url) or _clean(os.getenv("LINKEDIN_PROFILE_URL"))
    resolved_completed = _clean(leetcode_completed_ids) or _clean(os.getenv("LEETCODE_COMPLETED_IDS"))
    repo_text = repo_inventory or ""
    signals = _detect_signals(repo_text)

    lines = [
        "# Career Growth Report",
        f"Career target summary: {_role_label(resolved_target)}",
        f"GitHub username: {resolved_github or 'not set'}",
        f"LinkedIn profile URL: {resolved_linkedin or 'not set'}",
        "",
        _build_linkedin_section(resolved_target, signals),
        "",
        _build_leetcode_section(resolved_target, resolved_completed),
        "",
        _build_github_section(resolved_target, repo_text, resolved_github),
        "",
        "## Priority skill gaps",
        "Observed evidence: not enough evidence for a precise gap list beyond the repo inventory text.",
        f"Inference: For a {_role_label(resolved_target)} target, the highest-value gaps are usually proof of business impact, SQL fluency, clean project storytelling, and portfolio clarity.",
        "",
        "## 7-day action plan",
        "- Finish 3 SQL-heavy LeetCode problems from the recommended list.",
        "- Rewrite one GitHub README for recruiter readability.",
        "- Publish one LinkedIn case-study style post about a project.",
        "",
        "## 30-day action plan",
        "- Ship one end-to-end portfolio project for the target role.",
        "- Clean and pin the top 3 repositories.",
        "- Build a repeatable weekly LeetCode routine around the target role.",
        "",
        "## Confidence notes",
        "- GitHub claims should be treated as strongest when directly visible in repo inventory.",
        "- LinkedIn advice is inference-based unless profile content was explicitly provided.",
        "- LeetCode recommendations are deterministic from solved ids and target role.",
    ]
    return "\n".join(lines)
