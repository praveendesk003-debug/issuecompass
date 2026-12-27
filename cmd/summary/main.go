// Command summary turns IssueCompass JSON into a GitHub Actions job summary.
package main

import (
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"os"
	"strings"
)

type issue struct {
	Number     int      `json:"number"`
	Title      string   `json:"title"`
	URL        string   `json:"url"`
	Repository string   `json:"repository"`
	Score      int      `json:"score"`
	Labels     []string `json:"labels"`
	Reasons    []string `json:"reasons"`
}

type report struct {
	Version int     `json:"version"`
	Issues  []issue `json:"issues"`
}

func markdownCell(value string) string {
	value = strings.ReplaceAll(value, "|", "\\|")
	return strings.Join(strings.Fields(value), " ")
}

func render(data report) string {
	var out strings.Builder
	fmt.Fprintf(&out, "# IssueCompass shortlist\n\nFound **%d** open issues. Scores are heuristic sorting aids; review each source issue before starting.\n\n", len(data.Issues))
	if len(data.Issues) == 0 {
		out.WriteString("No issues matched the current scan and score filter.\n")
		return out.String()
	}
	out.WriteString("| Score | Issue | Repository | Labels | Why it surfaced |\n| ---: | --- | --- | --- | --- |\n")
	for _, item := range data.Issues {
		title := markdownCell(item.Title)
		url := strings.ReplaceAll(item.URL, ")", "%29")
		labels := "none"
		if len(item.Labels) > 0 {
			labels = markdownCell(strings.Join(item.Labels, ", "))
		}
		reasons := "No explanation provided"
		if len(item.Reasons) > 0 {
			reasons = markdownCell(strings.Join(item.Reasons, "; "))
		}
		link := title
		if url != "" {
			link = fmt.Sprintf("[%s](%s)", title, url)
		}
		fmt.Fprintf(&out, "| %d/100 | %s (#%d) | %s | %s | %s |\n", item.Score, link, item.Number, markdownCell(item.Repository), labels, reasons)
	}
	return out.String()
}

func readReport(path string, stdin io.Reader) (report, error) {
	var reader io.Reader = stdin
	if path != "" && path != "-" {
		file, err := os.Open(path)
		if err != nil {
			return report{}, fmt.Errorf("open input: %w", err)
		}
		defer file.Close()
		reader = file
	}
	var data report
	decoder := json.NewDecoder(reader)
	if err := decoder.Decode(&data); err != nil {
		return report{}, fmt.Errorf("read IssueCompass JSON: %w", err)
	}
	if data.Version != 1 {
		return report{}, fmt.Errorf("unsupported IssueCompass JSON version %d (expected 1)", data.Version)
	}
	if data.Issues == nil {
		return report{}, errors.New("IssueCompass JSON has no issues array")
	}
	return data, nil
}

func main() {
	input := flag.String("input", "-", "IssueCompass JSON file, or - for stdin")
	output := flag.String("output", os.Getenv("GITHUB_STEP_SUMMARY"), "summary file (defaults to GITHUB_STEP_SUMMARY or stdout)")
	flag.Parse()
	data, err := readReport(*input, os.Stdin)
	if err != nil {
		fmt.Fprintln(os.Stderr, "issuecompass-summary:", err)
		os.Exit(2)
	}
	text := render(data)
	if *output == "" || *output == "-" {
		fmt.Print(text)
		return
	}
	if err := os.WriteFile(*output, []byte(text), 0o600); err != nil {
		fmt.Fprintln(os.Stderr, "issuecompass-summary: write output:", err)
		os.Exit(2)
	}
}
