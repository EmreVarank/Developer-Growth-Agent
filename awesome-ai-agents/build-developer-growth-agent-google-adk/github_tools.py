from __future__ import annotations

import base64
import os
from typing import Any

import requests


API_ROOT = "https://api.github.com"
API_VERSION = "2022-11-28"


def resolve_github_username(username: str | None = None) -> str:
    """Resolve the most reliable GitHub username available."""
    candidate = (username or "").strip()
    if candidate:
        return candidate
    env_username = os.getenv("GITHUB_USERNAME", "").strip()
    if env_username:
        return env_username
    raise ValueError("GitHub username is required.")


def _headers(token: str | None = None) -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": API_VERSION,
        "User-Agent": "codex-github-growth-assistant",
    }
    token = (token or os.getenv("GITHUB_TOKEN") or "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _get(path: str, token: str | None = None, params: dict[str, Any] | None = None) -> Any:
    response = requests.get(
        f"{API_ROOT}{path}",
        headers=_headers(token),
        params=params,
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def list_user_repositories(
    username: str | None = None,
    *,
    token: str | None = None,
    max_repos: int | None = None,
    include_forks: bool = False,
) -> dict[str, Any]:
    """List a user's repositories ordered by recent activity."""
    resolved_username = resolve_github_username(username)
    if max_repos is None:
        try:
            max_repos = int(os.getenv("MAX_REPOS", "8"))
        except ValueError:
            max_repos = 8

    params = {
        "per_page": min(max_repos * 2, 100),
        "sort": "updated",
        "direction": "desc",
        "type": "owner",
    }

    fallback_used = False
    try:
        repos = _get(f"/users/{resolved_username}/repos", token=token, params=params)
    except requests.HTTPError as exc:
        status_code = getattr(exc.response, "status_code", None)
        env_username = os.getenv("GITHUB_USERNAME", "").strip()
        if status_code == 404 and env_username and env_username != resolved_username:
            repos = _get(f"/users/{env_username}/repos", token=token, params=params)
            resolved_username = env_username
            fallback_used = True
        else:
            raise

    selected = []
    for repo in repos:
        if not include_forks and repo.get("fork"):
            continue
        selected.append(
            {
                "name": repo.get("name"),
                "full_name": repo.get("full_name"),
                "html_url": repo.get("html_url"),
                "description": repo.get("description"),
                "language": repo.get("language"),
                "stargazers_count": repo.get("stargazers_count"),
                "forks_count": repo.get("forks_count"),
                "open_issues_count": repo.get("open_issues_count"),
                "archived": repo.get("archived"),
                "updated_at": repo.get("updated_at"),
                "default_branch": repo.get("default_branch"),
            }
        )
        if len(selected) >= max_repos:
            break

    return {
        "username": resolved_username,
        "count": len(selected),
        "repositories": selected,
        "fallback_used": fallback_used,
    }


def get_repository_snapshot(
    owner: str,
    repo: str,
    *,
    token: str | None = None,
    branch: str | None = None,
    max_files: int = 12,
    max_bytes_per_file: int = 12000,
) -> dict[str, Any]:
    """Return a compact snapshot of a repository."""
    repo_info = _get(f"/repos/{owner}/{repo}", token=token)
    default_branch = branch or repo_info.get("default_branch") or "main"
    languages = _get(f"/repos/{owner}/{repo}/languages", token=token)

    tree = _get(
        f"/repos/{owner}/{repo}/git/trees/{default_branch}",
        token=token,
        params={"recursive": 1},
    )
    tree_items = tree.get("tree", []) if isinstance(tree, dict) else []

    candidate_names = {
        "readme",
        "package.json",
        "pyproject.toml",
        "requirements.txt",
        "poetry.lock",
        "pdm.lock",
        "cargo.toml",
        "go.mod",
        "pom.xml",
        "build.gradle",
        "dockerfile",
        "makefile",
    }
    candidate_suffixes = (".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".cs", ".rb", ".md", ".yml", ".yaml")

    selected_paths = []
    for item in tree_items:
        if item.get("type") != "blob":
            continue
        path = item.get("path", "")
        lower = path.lower()
        base = lower.rsplit("/", 1)[-1]
        if base in candidate_names or lower.endswith(candidate_suffixes):
            selected_paths.append(path)
        if len(selected_paths) >= max_files:
            break

    files = []
    for path in selected_paths:
        content = _get(f"/repos/{owner}/{repo}/contents/{path}", token=token)
        text = ""
        if isinstance(content, dict) and content.get("type") == "file":
            encoded = content.get("content", "")
            if encoded:
                try:
                    text = base64.b64decode(encoded).decode("utf-8", errors="replace")
                except Exception:
                    text = ""
        if not text:
            continue
        if len(text) > max_bytes_per_file:
            text = text[:max_bytes_per_file] + "\n[truncated]"
        files.append(
            {
                "path": path,
                "size": content.get("size") if isinstance(content, dict) else None,
                "snippet": text,
            }
        )

    return {
        "repository": {
            "full_name": repo_info.get("full_name"),
            "html_url": repo_info.get("html_url"),
            "description": repo_info.get("description"),
            "homepage": repo_info.get("homepage"),
            "default_branch": default_branch,
            "language": repo_info.get("language"),
            "topics": repo_info.get("topics", []),
            "created_at": repo_info.get("created_at"),
            "updated_at": repo_info.get("updated_at"),
            "pushed_at": repo_info.get("pushed_at"),
            "stargazers_count": repo_info.get("stargazers_count"),
            "forks_count": repo_info.get("forks_count"),
            "open_issues_count": repo_info.get("open_issues_count"),
            "license": (repo_info.get("license") or {}).get("spdx_id"),
            "archived": repo_info.get("archived"),
            "fork": repo_info.get("fork"),
        },
        "languages": languages,
        "tree_sample": [item.get("path") for item in tree_items[:80]],
        "files": files,
    }
