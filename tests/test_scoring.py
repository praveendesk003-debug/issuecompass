from datetime import datetime, timezone
from issuecompass.scoring import is_pull_request, score_issue

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


def issue(**overrides):
    base = {"number": 7, "title": "Add a helpful example", "html_url": "https://github.com/example/project/issues/7",
        "body": "A clear description " * 20, "labels": [{"name": "good first issue"}], "comments": 2,
        "created_at": "2025-12-01T00:00:00Z", "updated_at": "2025-12-20T00:00:00Z",
        "user": {"login": "contributor"}, "repository": "example/project"}
    return base | overrides


def test_high_signal_issue_has_reasons_and_score():
    result = score_issue(issue(), now=NOW)
    assert result["score"] >= 80
    assert any("approachable-contribution label" in reason for reason in result["reasons"])
    assert result["url"].endswith("/7")


def test_stale_issue_loses_points():
    result = score_issue(issue(updated_at="2024-01-01T00:00:00Z"), now=NOW)
    assert result["score"] < 70
    assert any("over a year" in reason for reason in result["reasons"])


def test_pull_request_detection():
    assert is_pull_request({"pull_request": {"url": "https://api.github.com"}})
    assert not is_pull_request({"number": 1})


def test_score_is_clamped():
    result = score_issue(issue(labels=[{"name": "good first issue"}, {"name": "invalid"}], body=""), now=NOW)
    assert 0 <= result["score"] <= 100
