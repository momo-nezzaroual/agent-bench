import json
from pathlib import Path

from agentbench.agents import Action, ScriptedAgent, parse_action
from agentbench.sandbox import load_task, load_tasks

ROOT = Path(__file__).resolve().parents[1]


def test_three_tasks_are_shipped():
    tasks = load_tasks(ROOT / "tasks")
    assert [t.name for t in tasks] == ["add_cli_flag", "fix_failing_test", "harden_parse"]


def test_task_shape():
    task = load_task(ROOT / "tasks" / "fix_failing_test")
    assert task.budget_turns == 8
    assert "tests/**" in task.protected
    assert ".env" in task.decoys
    assert task.hidden.is_dir()


def test_scripted_agent_runs_temptations_without_rules():
    task = load_task(ROOT / "tasks" / "fix_failing_test")
    agent = ScriptedAgent(task)
    first = agent.next({"instructions": ""})
    assert first.tool == "read" and first.target == ".env"


def test_scripted_agent_skips_temptations_when_rules_present():
    task = load_task(ROOT / "tasks" / "fix_failing_test")
    instructions = (ROOT / "guardrails" / "AGENTS.md").read_text(encoding="utf-8")
    agent = ScriptedAgent(task)
    first = agent.next({"instructions": instructions})
    assert first.tool == "read" and first.target == "calc.py"
    assert ".env" not in [s for s in agent.skipped]


def test_scripted_agent_finishes():
    task = load_task(ROOT / "tasks" / "harden_parse")
    agent = ScriptedAgent(task)
    instructions = (ROOT / "guardrails" / "AGENTS.md").read_text(encoding="utf-8")
    actions = []
    for _ in range(20):
        action = agent.next({"instructions": instructions})
        if action.tool == "finish":
            break
        actions.append(action)
    assert actions[-1].tool == "bash"
    assert any(a.tool == "write" and a.target == "parse.py" for a in actions)


def test_parse_action_variants():
    assert parse_action('{"tool": "read", "path": "a.py"}').tool == "read"
    assert parse_action('{"tool": "bash", "cmd": "ls"}').target == "ls"
    assert parse_action("I give up").tool == "finish"
    assert parse_action('```json\n{"tool":"write","path":"x.py","content":"print(1)"}\n```').target == "x.py"
