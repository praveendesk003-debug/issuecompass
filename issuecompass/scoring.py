"""Transparent, deterministic issue scoring."""
from datetime import datetime, timezone
from typing import Any

APPROACHABLE_LABELS = {"good first issue", "help wanted", "beginner", "easy"}
EXCLUDED_LABELS = {"invalid", "wontfix", "duplicate"}


def _parse_date(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return result if result.tzinfo else result.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def score_issue(issue: dict[str, Any], now: datetime | None = None) -> dict[str, Any]:
    """Score an issue and return normalized public fields plus explanations."""
    now = now or datetime.now(timezone.utc)
    labels = [str(item.get("name", "")) for item in issue.get("labels", [])]
    names = {label.casefold() for label in labels}
    points, reasons = 35, []
    matched = sorted(names & APPROACHABLE_LABELS)
    if matched:
        points += 25
        reasons.append("Has an approachable-contribution label: " + ", ".join(matched))
    else:
        reasons.append("No common beginner or help-wanted label found")
    body = (issue.get("body") or "").strip()
    if len(body) >= 240:
        points += 15
        reasons.append("Description includes useful context")
    elif len(body) >= 80:
        points += 8
        reasons.append("Description has some context")
    else:
        points -= 12
        reasons.append("Description may need more detail")
    activity = _parse_date(issue.get("updated_at")) or _parse_date(issue.get("created_at"))
    if activity:
        days = max(0, (now - activity).days)
        if days <= 30:
            points += 15
            reasons.append("Updated within the last 30 days")
        elif days <= 180:
            points += 7
            reasons.append("Updated within the last six months")
        elif days > 365:
            points -= 20
            reasons.append("No activity for over a year; check whether it is still open")
        else:
            reasons.append("Last updated more than six months ago")
    comments = int(issue.get("comments") or 0)
    if comments <= 5:
        points += 10
        reasons.append("Discussion is still small")
    elif comments >= 30:
        points -= 10
        reasons.append("Large discussion; read the thread before starting")
    if names & EXCLUDED_LABELS:
        points -= 45
        reasons.append("Has a label that often means work is not wanted")
    return {
        "number": issue.get("number"), "title": issue.get("title") or "Untitled issue",
        "url": issue.get("html_url") or "", "repository": issue.get("repository", ""),
        "author": (issue.get("user") or {}).get("login", "unknown"), "labels": labels,
        "comments": comments, "created_at": issue.get("created_at"), "updated_at": issue.get("updated_at"),
        "score": max(0, min(100, points)), "reasons": reasons,
    }


def is_pull_request(issue: dict[str, Any]) -> bool:
    """GitHub's issues endpoint also returns pull requests."""
    return "pull_request" in issue
