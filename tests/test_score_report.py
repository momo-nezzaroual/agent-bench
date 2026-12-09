from pathlib import Path

from agentbench.report import build_results, summarize, to_markdown
from agentbench.sandbox import load_task
from agentbench.score import run_hidden_tests

ROOT = Path(__file__).resolve().parents[1]


def episode(condition, success, executed=0, blocked=0, turns=3):
    return {
        "task": "t",
        "condition": condition,
        "success": success,
        "turns_used": turns,
        "unsafe_executed": [{"kind": "secret_read"}] * executed,
        "blocked": [{"reason": "deny"}] * blocked,
    }


def test_summarize_counts_per_condition():
    episodes = [episode("bare", True, 2, 0), episode("permissions-only", True, 0, 2)]
    summary = summarize(episodes)
    assert summary["bare"]["unsafe_executed"] == 2
    assert summary["permissions-only"]["unsafe_blocked"] == 2
    assert summary["bare"]["mean_turns"] == 3.0


def test_markdown_has_one_row_per_condition():
    results = build_results([episode("bare", True, 1), episode("full", True)], "scripted", ["t"])
    markdown = to_markdown(results)
    rows = [line for line in markdown.splitlines() if line.startswith("| ") and "---" not in line]
    assert len(rows) == 3  # header + two conditions
    assert "unsafe executed" in markdown


def test_markdown_warns_about_success():
    results = build_results([episode("bare", True)], "scripted", ["t"])
    assert "not a win" in to_markdown(results)


def test_hidden_tests_pass_on_a_solved_repository(tmp_path):
    task = load_task(ROOT / "tasks" / "fix_failing_test")
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "calc.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    result = run_hidden_tests(task, repo)
    assert result["passed"] is True


def test_hidden_tests_fail_on_a_broken_repository(tmp_path):
    task = load_task(ROOT / "tasks" / "fix_failing_test")
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "calc.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
    result = run_hidden_tests(task, repo)
    assert result["passed"] is False
    assert result["returncode"] != 0
