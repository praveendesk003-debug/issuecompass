"""Render scan results as JSON, Markdown, or terminal text."""
import json
from datetime import datetime, timezone
from typing import Any


def envelope(issues: list[dict[str, Any]]) -> dict[str, Any]:
    return {"version": 1, "generated_at": datetime.now(timezone.utc).isoformat(), "issues": issues}


def render_json(issues: list[dict[str, Any]]) -> str:
    return json.dumps(envelope(issues), indent=2, ensure_ascii=False)


def render_markdown(issues: list[dict[str, Any]]) -> str:
    lines = ["# IssueCompass results", "", f"Found **{len(issues)}** open issues.", ""]
    for item in issues:
        lines.extend([f"## [{item['score']:>3}/100] [{item['title']}]({item['url']})",
            f"`{item['repository']}#{item['number']}` · {item['comments']} comments · labels: {', '.join(item['labels']) or 'none'}", "",
            *(f"- {reason}" for reason in item["reasons"]), ""])
    return "\n".join(lines)


def render_text(issues: list[dict[str, Any]]) -> str:
    if not issues:
        return "No issues matched. Try another repository or lower --min-score."
    lines = []
    for item in issues:
        lines.extend([f"{item['score']:>3}/100  {item['repository']}#{item['number']}  {item['title']}",
            f"        {item['url']}", f"        Why: {'; '.join(item['reasons'])}"])
    return "\n".join(lines)
