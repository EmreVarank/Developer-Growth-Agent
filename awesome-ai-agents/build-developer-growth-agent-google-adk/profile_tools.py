from __future__ import annotations

import os
from urllib.parse import urlparse


def _clean(value: str | None) -> str:
    return (value or "").strip()


def _normalize_url(url: str | None) -> str:
    value = _clean(url)
    if not value:
        return ""
    if value.startswith(("http://", "https://")):
        return value
    return f"https://{value.lstrip('/')}"


def _extract_path_slug(url: str) -> str:
    if not url:
        return ""
    parsed = urlparse(url)
    segments = [segment for segment in parsed.path.split("/") if segment]
    return segments[-1] if segments else ""


def get_profile_targets(
    github_username: str | None = None,
    *,
    leetcode_username: str | None = None,
    leetcode_profile_url: str | None = None,
    linkedin_profile_url: str | None = None,
    leetcode_completed_ids: str | None = None,
    career_target: str | None = None,
) -> dict[str, object]:
    """Resolve configured profile identifiers for the roadmap flow."""
    resolved_github = _clean(github_username) or _clean(os.getenv("GITHUB_USERNAME"))
    resolved_leetcode_username = _clean(leetcode_username) or _clean(os.getenv("LEETCODE_USERNAME"))
    resolved_leetcode_url = _normalize_url(leetcode_profile_url or os.getenv("LEETCODE_PROFILE_URL"))
    resolved_linkedin_url = _normalize_url(linkedin_profile_url or os.getenv("LINKEDIN_PROFILE_URL"))
    resolved_leetcode_completed_ids = _clean(leetcode_completed_ids) or _clean(os.getenv("LEETCODE_COMPLETED_IDS"))
    resolved_career_target = _clean(career_target) or _clean(os.getenv("CAREER_TARGET"))

    if not resolved_leetcode_username and resolved_leetcode_url:
        resolved_leetcode_username = _extract_path_slug(resolved_leetcode_url)

    linkedin_slug = _extract_path_slug(resolved_linkedin_url)

    profiles = {
        "github": {
            "configured": bool(resolved_github),
            "username": resolved_github,
        },
        "leetcode": {
            "configured": bool(resolved_leetcode_username or resolved_leetcode_url),
            "username": resolved_leetcode_username,
            "profile_url": resolved_leetcode_url,
            "completed_ids": resolved_leetcode_completed_ids,
        },
        "linkedin": {
            "configured": bool(resolved_linkedin_url),
            "profile_url": resolved_linkedin_url,
            "public_slug": linkedin_slug,
        },
        "career": {
            "configured": bool(resolved_career_target),
            "target_role": resolved_career_target,
        },
    }

    missing_profiles = [name for name, data in profiles.items() if not data.get("configured")]

    return {
        "profiles": profiles,
        "missing_profiles": missing_profiles,
        "analysis_scope": {
            "github_analysis": bool(resolved_github),
            "leetcode_track": bool(resolved_leetcode_username or resolved_leetcode_url),
            "linkedin_track": bool(resolved_linkedin_url),
            "career_targeting": bool(resolved_career_target),
        },
        "notes": [
            "GitHub is the only live evidence source in the current version.",
            "LeetCode uses manual solved-problem tracking in the current version.",
            "LinkedIn inputs are used to tailor the roadmap sections.",
            "Career target is used to specialize GitHub, LeetCode, and LinkedIn advice.",
        ],
    }
