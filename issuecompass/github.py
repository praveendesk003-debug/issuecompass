"""Small, read-only GitHub REST client using the standard library."""
import json
import os
import urllib.error
import urllib.request
from typing import Any

API = "https://api.github.com"


class GitHubError(RuntimeError):
    """An actionable GitHub API or network error."""


def fetch_open_issues(repository: str, limit: int = 30) -> list[dict[str, Any]]:
    parts = repository.split("/")
    if len(parts) != 2 or not all(parts):
        raise GitHubError(f"Invalid repository '{repository}'. Use OWNER/REPO.")
    if limit < 1:
        raise GitHubError("Limit must be at least 1.")
    owner, repo = parts
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "IssueCompass/0.1"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    results, page = [], 1
    while len(results) < limit:
        count = min(100, limit - len(results) + 20)
        url = f"{API}/repos/{owner}/{repo}/issues?state=open&per_page={count}&page={page}"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=15) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise GitHubError(f"Repository '{repository}' was not found or is not public.") from exc
            if exc.code == 403:
                raise GitHubError("GitHub rate limit or access restriction. Set GITHUB_TOKEN and try again.") from exc
            raise GitHubError(f"GitHub returned HTTP {exc.code} for '{repository}'.") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise GitHubError(f"Could not reach GitHub: {exc}") from exc
        if not isinstance(payload, list):
            raise GitHubError(f"Unexpected response while reading '{repository}'.")
        batch = [item for item in payload if not item.get("pull_request")]
        for item in batch:
            item["repository"] = repository
        results.extend(batch)
        if len(payload) < count:
            break
        page += 1
    return results[:limit]
