package main

import (
	"strings"
	"testing"
)

func TestRenderIncludesLinkScoreAndExplanation(t *testing.T) {
	data := report{Version: 1, Issues: []issue{{Number: 12, Title: "Improve examples", URL: "https://github.com/demo/repo/issues/12", Repository: "demo/repo", Score: 82, Labels: []string{"help wanted"}, Reasons: []string{"recent activity", "clear description"}}}}
	got := render(data)
	for _, want := range []string{"82/100", "[Improve examples](https://github.com/demo/repo/issues/12)", "demo/repo", "help wanted", "recent activity; clear description"} {
		if !strings.Contains(got, want) {
			t.Errorf("render() missing %q", want)
		}
	}
}

func TestRenderEscapesTablePipes(t *testing.T) {
	got := markdownCell("one | two\nthree")
	if got != `one \| two three` {
		t.Fatalf("markdownCell() = %q", got)
	}
}

func TestRenderEmptyReport(t *testing.T) {
	got := render(report{Version: 1, Issues: []issue{}})
	if !strings.Contains(got, "No issues matched") {
		t.Fatalf("render() should explain an empty result, got %q", got)
	}
}
