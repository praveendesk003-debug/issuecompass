# IssueCompass 🧭

**Find open-source issues you can actually contribute to.** IssueCompass scans public GitHub repositories, scores open issues with transparent signals, and explains why each one scored well. No opaque ranking and no account required for a first scan.

Project home: [github.com/praveendesk003-debug/issuecompass](https://github.com/praveendesk003-debug/issuecompass) · [Live app](https://praveendesk003-debug.github.io/issuecompass/)

Founded and led by [@praveendesk003-debug](https://github.com/praveendesk003-debug).

## Stack

- **Python** powers the CLI and explainable scoring rules.
- **TypeScript** powers the interactive browser dashboard.
- **Go** powers a small workflow-summary utility that makes scan results easy to share in CI.
- **HTML and CSS** provide the accessible, responsive interface.
- **GitHub Actions YAML** builds the project and deploys the dashboard.

## Why?

A `good first issue` label can be stale, vague, or missing. IssueCompass combines explainable clues—contribution labels, useful descriptions, recent activity, and manageable discussion—then shows both the score and its reasons. The score is a sorting aid, not a promise. Read the issue and follow the project's contribution guidance.

## Quick start

Requires Python 3.10+. The CLI uses only the standard library.

```bash
git clone https://github.com/praveendesk003-debug/issuecompass.git
cd issuecompass
python -m pip install .
issuecompass scan pallets/flask --limit 30 --format markdown
issuecompass scan pallets/flask --format json --output issues.json
```

For higher GitHub API limits, set `GITHUB_TOKEN` in your environment. The token is never written to output.

```powershell
$env:GITHUB_TOKEN = "your-token"
```

## Scoring signals

| Signal | Effect |
| --- | --- |
| `good first issue`, `help wanted`, `beginner`, or `easy` label | Strong positive |
| Useful issue description | Positive |
| Recent activity | Positive |
| Small discussion | Small positive |
| Missing description, very old activity, large discussion | Negative |

Every result includes a link and human-readable reasons. The tool does not claim that an issue is safe, easy, or guaranteed to be accepted.

## CLI

```text
issuecompass scan OWNER/REPO [OWNER/REPO ...]
  --limit N             maximum issues per repository (default: 30)
  --format text|markdown|json
  --output PATH         write output to a file
  --min-score N         include issues at or above score 0–100
  --include-stale       include issues inactive for over a year
```

## Dashboard

`web/` is a responsive TypeScript dashboard. It opens a JSON export locally in your browser; it does not upload or store scan data.

```bash
cd web
npm install
npm run dev
```

The Go summary helper writes a scan to the GitHub Actions job summary (or stdout):

```bash
go run ./cmd/summary -input issues.json
```

## Privacy and API behavior

- Read-only requests to GitHub's public API, with a short timeout and descriptive User-Agent.
- No analytics. Scan results stay on your machine.
- Token is optional, read from `GITHUB_TOKEN`, and never logged or exported.
- Respect GitHub API limits and each target project's contribution rules.

## Contributing

Docs, tests, scoring ideas, translations, and code are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Good small tasks include improving an explanation, keyboard navigation, or the maintainer-facing roadmap. Keep scoring explainable and add tests for behavior changes.

## Roadmap

- [x] Explainable issue scoring
- [x] Text, Markdown, and JSON CLI output
- [x] Local JSON dashboard with search and filters
- [x] Go helper for GitHub Actions Markdown summaries
- [ ] GitHub Action workflow summary
- [ ] More forge adapters behind a shared interface
- [ ] Maintainer mode to find issues needing clearer descriptions

## License

MIT. See [LICENSE](LICENSE).
