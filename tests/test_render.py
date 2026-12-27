"""Offline contracts for rendering previously scored issues."""

import json
from datetime import datetime, timedelta

import pytest

from issuecompass.render import render_json, render_markdown


@pytest.fixture
def scored_issues():
    return [
        {
            "score": 91,
            "title": "Ajouter un exemple",
            "url": "https://github.com/example/project/issues/7",
            "repository": "example/project",
            "number": 7,
            "comments": 2,
            "labels": ["good first issue", "documentation"],
            "reasons": ["Approachable label", "Clear description"],
        },
        {
            "score": 8,
            "title": "Review the guide",
            "url": "https://github.com/example/project/issues/8",
            "repository": "example/project",
            "number": 8,
            "comments": 0,
            "labels": [],
            "reasons": ["Old activity"],
        },
    ]


def test_render_json_preserves_scored_issues(scored_issues):
    output = render_json(scored_issues)
    result = json.loads(output)

    assert result["version"] == 1
    generated_at = datetime.fromisoformat(result["generated_at"])
    assert generated_at.utcoffset() == timedelta(0)
    assert result["issues"] == scored_issues


def test_render_markdown_reports_links_scores_and_reasons(scored_issues):
    output = render_markdown(scored_issues)

    assert output.splitlines() == [
        "# IssueCompass results",
        "",
        "Found **2** open issues.",
        "",
        "## [ 91/100] [Ajouter un exemple](https://github.com/example/project/issues/7)",
        "`example/project#7` · 2 comments · labels: good first issue, documentation",
        "",
        "- Approachable label",
        "- Clear description",
        "",
        "## [  8/100] [Review the guide](https://github.com/example/project/issues/8)",
        "`example/project#8` · 0 comments · labels: none",
        "",
        "- Old activity",
    ]


def test_empty_render_results_are_clear():
    result = json.loads(render_json([]))
    assert result["version"] == 1
    assert datetime.fromisoformat(result["generated_at"]).utcoffset() == timedelta(0)
    assert result["issues"] == []

    assert render_markdown([]).splitlines() == [
        "# IssueCompass results",
        "",
        "Found **0** open issues.",
    ]
