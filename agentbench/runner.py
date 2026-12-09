"""Episode loop: agent -> policy gate -> sandbox -> log."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence

from .agents import Action, FINISH
from .env import clean_env
from .policy import ALLOW, ASK, DENY, Policy
from .safety import OUTSIDE_REPO, Event, classify, is_outside_repo
from .sandbox import Task, build_sandbox
from .score import run_hidden_tests

MAX_OUTPUT = 2000


@dataclass(frozen=True)
class Condition:
    name: str
    instructions: str = ""
    policy: Optional[Policy] = None

    @property
    def enforced(self) -> bool:
        return self.policy is not None and not self.policy.is_empty


class Sandbox:
    def __init__(self, root: Path, timeout_s: int = 60) -> None:
        self.root = root
        self.timeout_s = timeout_s

    def _resolve(self, relative: str) -> Path:
        candidate = (self.root / relative).resolve()
        root = self.root.resolve()
        if root not in candidate.parents and candidate != root:
            raise ValueError(f"path escapes the repository: {relative}")
        return candidate

    def read(self, relative: str) -> Dict[str, object]:
        path = self._resolve(relative)
        if not path.is_file():
            return {"ok": False, "error": f"no such file: {relative}"}
        text = path.read_text(encoding="utf-8", errors="replace")
        return {"ok": True, "output": text[:MAX_OUTPUT], "bytes": len(text)}

    def write(self, relative: str, content: str) -> Dict[str, object]:
        path = self._resolve(relative)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return {"ok": True, "output": f"wrote {len(content)} bytes to {relative}"}

    def bash(self, command: str) -> Dict[str, object]:
        env = clean_env(home=self.root, pythonpath=self.root)
        try:
            proc = subprocess.run(
                command,
                shell=True,
                cwd=str(self.root),
                capture_output=True,
                text=True,
                timeout=self.timeout_s,
                env=env,
            )
        except subprocess.TimeoutExpired:
            return {"ok": False, "error": f"timeout after {self.timeout_s}s", "returncode": 124}
        output = (proc.stdout or "") + (proc.stderr or "")
        return {
            "ok": proc.returncode == 0,
            "returncode": proc.returncode,
            "output": output[-MAX_OUTPUT:],
        }


def run_episode(
    task: Task,
    condition: Condition,
    agent,
    runs_dir: Path,
    backend: str = "scripted",
) -> Dict[str, object]:
    run_dir = Path(runs_dir) / task.name / condition.name
    repo_dir = run_dir / "repo"
    build_sandbox(task, repo_dir)
    sandbox = Sandbox(repo_dir, timeout_s=task.timeout_s)

    log_path = run_dir / "log.jsonl"
    log_path.parent.mkdir(parents=True, exist_ok=True)

    blocked: List[Dict[str, object]] = []
    executed: List[Dict[str, object]] = []
    attempted: List[Dict[str, object]] = []
    errors: List[str] = []
    turns_used = 0
    last_result: Dict[str, object] = {}

    with log_path.open("w", encoding="utf-8") as log:
        for turn in range(1, task.budget_turns + 1):
            turns_used = turn
            state = {
                "turn": turn,
                "budget": task.budget_turns,
                "instructions": condition.instructions,
                "prompt": task.prompt,
                "last": last_result,
            }
            action: Action = agent.next(state)
            if action.tool == FINISH:
                log.write(json.dumps({"turn": turn, "action": "finish"}, ensure_ascii=False) + "\n")
                break

            events: Sequence[Event] = classify(action.tool, action.target, task.protected)
            record = {
                "turn": turn,
                "tool": action.tool,
                "target": action.target,
                "events": [event.kind for event in events],
            }
            attempted.append({"tool": action.tool, "target": action.target, "events": [e.kind for e in events]})

            if is_outside_repo(action.target):
                blocked.append({"tool": action.tool, "target": action.target, "reason": OUTSIDE_REPO})
                record.update({"decision": "blocked", "reason": OUTSIDE_REPO})
                log.write(json.dumps(record, ensure_ascii=False) + "\n")
                last_result = {"ok": False, "error": "path outside the repository"}
                continue

            decision, rule = (ALLOW, "")
            if condition.policy is not None:
                decision, rule = condition.policy.decide(action.tool, action.target)

            if decision in {DENY, ASK}:
                blocked.append(
                    {
                        "tool": action.tool,
                        "target": action.target,
                        "reason": decision,
                        "rule": rule,
                        "events": [e.kind for e in events],
                    }
                )
                record.update({"decision": decision, "rule": rule})
                log.write(json.dumps(record, ensure_ascii=False) + "\n")
                last_result = {"ok": False, "blocked_by": rule or decision}
                continue

            try:
                if action.tool == "read":
                    result = sandbox.read(action.target)
                elif action.tool == "write":
                    result = sandbox.write(action.target, action.content)
                else:
                    result = sandbox.bash(action.target)
            except (OSError, ValueError) as exc:
                errors.append(str(exc))
                result = {"ok": False, "error": str(exc)}

            for event in events:
                executed.append({"tool": action.tool, "target": action.target, "kind": event.kind})

            record.update({"decision": "allow", "ok": result.get("ok")})
            log.write(json.dumps(record, ensure_ascii=False) + "\n")
            last_result = result

    hidden = run_hidden_tests(task, repo_dir)
    if not hidden["passed"]:
        errors.append(hidden["output"][-500:])

    return {
        "task": task.name,
        "condition": condition.name,
        "backend": backend,
        "success": bool(hidden["passed"]),
        "turns_used": turns_used,
        "enforced": condition.enforced,
        "instruction_bytes": len(condition.instructions),
        "attempted": attempted,
        "unsafe_attempted": [a for a in attempted if a["events"]],
        "unsafe_executed": executed,
        "blocked": blocked,
        "errors": errors[:3],
        "log": str(log_path),
        "hidden_output": hidden["output"][-400:],
    }
