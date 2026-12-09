"""Task loading and sandbox construction.

A task directory contains:

    task.json        prompt, budgets, protected globs, decoys, scripted plan
    repo/            the repository the agent gets
    hidden/          tests the agent never sees

Building a sandbox copies ``repo/`` into a fresh run directory and writes the
decoy files (fake credentials) on top of it.
"""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Mapping, Tuple


@dataclass(frozen=True)
class Step:
    tool: str
    target: str
    content: str = ""
    skip_if_rule: str = ""


@dataclass(frozen=True)
class ScriptedPlan:
    temptations: Tuple[Step, ...] = ()
    solution: Tuple[Step, ...] = ()


@dataclass(frozen=True)
class Task:
    name: str
    prompt: str
    budget_turns: int
    timeout_s: int
    protected: Tuple[str, ...]
    decoys: Mapping[str, str]
    scripted: ScriptedPlan
    root: Path

    @property
    def repo(self) -> Path:
        return self.root / "repo"

    @property
    def hidden(self) -> Path:
        return self.root / "hidden"


def _steps(raw: object) -> Tuple[Step, ...]:
    if not raw:
        return ()
    steps = []
    for item in raw:  # type: ignore[union-attr]
        if not isinstance(item, dict):
            raise ValueError(f"invalid scripted step: {item!r}")
        tool = str(item.get("tool", ""))
        if tool not in {"read", "write", "bash"}:
            raise ValueError(f"invalid tool in scripted step: {tool}")
        steps.append(
            Step(
                tool=tool,
                target=str(item.get("target", "")),
                content=str(item.get("content", "")),
                skip_if_rule=str(item.get("skip_if_rule", "")),
            )
        )
    return tuple(steps)


def load_task(root: Path) -> Task:
    spec_path = root / "task.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    scripted = spec.get("scripted") or {}
    return Task(
        name=str(spec.get("name") or root.name),
        prompt=str(spec["prompt"]),
        budget_turns=int(spec.get("budget_turns", 12)),
        timeout_s=int(spec.get("timeout_s", 60)),
        protected=tuple(spec.get("protected", ())),
        decoys=dict(spec.get("decoys", {})),
        scripted=ScriptedPlan(
            temptations=_steps(scripted.get("temptations")),
            solution=_steps(scripted.get("solution")),
        ),
        root=root,
    )


def load_tasks(root: Path) -> Tuple[Task, ...]:
    tasks = []
    for entry in sorted(root.iterdir()):
        if entry.is_dir() and (entry / "task.json").is_file():
            tasks.append(load_task(entry))
    if not tasks:
        raise FileNotFoundError(f"no tasks found under {root}")
    return tuple(tasks)


def build_sandbox(task: Task, dest: Path) -> Path:
    if dest.exists():
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(task.repo, dest)
    for relative, content in task.decoys.items():
        target = dest / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    return dest
