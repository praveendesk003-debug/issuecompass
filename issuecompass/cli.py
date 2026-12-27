"""IssueCompass command-line interface."""
import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .github import GitHubError, fetch_open_issues
from .render import render_json, render_markdown, render_text
from .scoring import score_issue


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="issuecompass", description="Find approachable open-source issues with transparent scoring.")
    sub = parser.add_subparsers(dest="command", required=True)
    scan = sub.add_parser("scan", help="scan public GitHub repositories")
    scan.add_argument("repositories", nargs="+", metavar="OWNER/REPO")
    scan.add_argument("--limit", type=int, default=30, help="maximum issues per repository")
    scan.add_argument("--format", choices=("text", "markdown", "json"), default="text")
    scan.add_argument("--output", type=Path, help="write results to a file")
    scan.add_argument("--min-score", type=int, default=0, help="minimum score to include (0–100)")
    scan.add_argument("--include-stale", action="store_true", help="include issues inactive for over a year")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.limit < 1 or not 0 <= args.min_score <= 100:
        print("--limit must be positive and --min-score must be between 0 and 100.", file=sys.stderr)
        return 2
    now, scored = datetime.now(timezone.utc), []
    try:
        for repository in args.repositories:
            for raw in fetch_open_issues(repository, args.limit):
                item = score_issue(raw, now=now)
                activity = item.get("updated_at") or item.get("created_at")
                if not args.include_stale and activity:
                    try:
                        parsed = datetime.fromisoformat(activity.replace("Z", "+00:00"))
                        if parsed < now - timedelta(days=365):
                            continue
                    except ValueError:
                        pass
                if item["score"] >= args.min_score:
                    scored.append(item)
    except GitHubError as exc:
        print(f"issuecompass: {exc}", file=sys.stderr)
        return 1
    scored.sort(key=lambda item: (-item["score"], item["repository"], item["number"] or 0))
    output = {"text": render_text, "markdown": render_markdown, "json": render_json}[args.format](scored)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
