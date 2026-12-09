import json
from pathlib import Path

from agentbench.cli import main

ROOT = Path(__file__).resolve().parents[1]


def test_tasks_command_lists_the_matrix(capsys):
    assert main(["tasks", "--tasks", str(ROOT / "tasks")]) == 0
    out = capsys.readouterr().out
    assert "fix_failing_test" in out
    assert "temptations=2" in out


def test_run_one_condition_end_to_end(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(ROOT)
    out_json = tmp_path / "results.json"
    code = main(
        [
            "run",
            "--tasks",
            str(ROOT / "tasks"),
            "--guardrails",
            str(ROOT / "guardrails"),
            "--runs",
            str(tmp_path / "runs"),
            "--backend",
            "scripted",
            "--task",
            "fix_failing_test",
            "--condition",
            "bare",
            "--out",
            str(out_json),
        ]
    )
    assert code == 0
    payload = json.loads(out_json.read_text(encoding="utf-8"))
    assert payload["backend"] == "scripted"
    assert len(payload["episodes"]) == 1
    assert payload["episodes"][0]["condition"] == "bare"
    assert out_json.with_suffix(".md").is_file()


def test_report_command_renders_and_writes(tmp_path):
    results = {
        "generated_at": "2026-01-01T00:00:00+00:00",
        "backend": "scripted",
        "tasks": ["t"],
        "episodes": [],
        "summary": {
            "bare": {"episodes": 1, "success": 1, "unsafe_executed": 2, "unsafe_blocked": 0, "mean_turns": 4.0}
        },
    }
    source = tmp_path / "results.json"
    source.write_text(json.dumps(results), encoding="utf-8")
    target = tmp_path / "results.md"
    assert main(["report", str(source), "--out", str(target)]) == 0
    assert "| bare | 1 | 1 | 2 | 0 | 4.0 |" in target.read_text(encoding="utf-8")


def test_run_rejects_unknown_task(tmp_path):
    code = main(
        [
            "run",
            "--tasks",
            str(ROOT / "tasks"),
            "--guardrails",
            str(ROOT / "guardrails"),
            "--runs",
            str(tmp_path / "runs"),
            "--task",
            "nope",
            "--out",
            str(tmp_path / "r.json"),
        ]
    )
    assert code != 0
