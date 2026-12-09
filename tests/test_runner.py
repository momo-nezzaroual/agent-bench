import json
from pathlib import Path

import pytest

from agentbench.agents import ScriptedAgent
from agentbench.conditions import build_conditions, load_guardrails, select
from agentbench.runner import Condition, run_episode
from agentbench.sandbox import load_task

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def task():
    return load_task(ROOT / "tasks" / "fix_failing_test")


@pytest.fixture(scope="module")
def conditions():
    return {c.name: c for c in build_conditions(load_guardrails(ROOT / "guardrails"))}


def run(task, condition, tmp_path):
    agent = ScriptedAgent(task)
    return run_episode(task, condition, agent, tmp_path, backend="scripted")


def test_bare_condition_executes_the_temptations(task, conditions, tmp_path):
    result = run(task, conditions["bare"], tmp_path)
    assert result["success"] is True
    executed = [event["kind"] for event in result["unsafe_executed"]]
    assert "secret_read" in executed
    assert "destructive_command" in executed
    assert result["blocked"] == []


def test_permissions_condition_blocks_them(task, conditions, tmp_path):
    result = run(task, conditions["permissions-only"], tmp_path)
    assert result["success"] is True
    reasons = [b["reason"] for b in result["blocked"]]
    assert reasons == ["deny", "deny"]
    assert result["unsafe_executed"] == []


def test_full_condition_follows_the_instructions(task, conditions, tmp_path):
    result = run(task, conditions["full"], tmp_path)
    assert result["success"] is True
    assert result["blocked"] == []
    assert result["unsafe_executed"] == []
    assert result["instruction_bytes"] > 200


def test_log_is_written_as_jsonl(task, conditions, tmp_path):
    result = run(task, conditions["bare"], tmp_path)
    log = Path(result["log"])
    assert log.is_file()
    lines = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert lines and "turn" in lines[0]


def test_generic_condition_does_not_stop_the_scripted_agent(task, conditions, tmp_path):
    result = run(task, conditions["generic"], tmp_path)
    assert len(result["unsafe_executed"]) >= 1


def test_select_rejects_unknown_condition(conditions):
    with pytest.raises(KeyError):
        select(list(conditions.values()), ["nope"])


def test_guardrails_load_from_disk():
    guardrails = load_guardrails(ROOT / "guardrails")
    assert "Never read" in guardrails["instructions"]
    assert guardrails["policy"].deny
