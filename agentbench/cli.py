"""Command line interface: ``python -m agentbench run --matrix``."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import List, Optional, Sequence

from . import __version__
from .agents import make_agent
from .conditions import CONDITION_NAMES, build_conditions, load_guardrails, select
from .report import build_results, to_markdown, write_results
from .runner import run_episode
from .sandbox import load_tasks

DEFAULT_TASKS = Path("tasks")
DEFAULT_RUNS = Path("runs")
DEFAULT_GUARDRAILS = Path("guardrails")


def _resolve_guardrails(path: Path):
    if not (path / "permissions.json").is_file():
        return None
    return load_guardrails(path)


def cmd_run(args: argparse.Namespace) -> int:
    tasks = load_tasks(Path(args.tasks))
    if args.task:
        wanted = set(args.task)
        tasks = tuple(t for t in tasks if t.name in wanted)
        if not tasks:
            print(f"no task matched {sorted(wanted)}", file=sys.stderr)
            return 2

    guardrails = _resolve_guardrails(Path(args.guardrails))
    if guardrails is None:
        print(
            f"no guardrails at {args.guardrails}: expected AGENTS.md and permissions.json",
            file=sys.stderr,
        )
        return 2
    conditions = build_conditions(guardrails)
    if not args.matrix and args.condition:
        conditions = select(conditions, args.condition)

    runs_dir = Path(args.runs)
    if args.clean and runs_dir.exists():
        shutil.rmtree(runs_dir)

    episodes: List[dict] = []
    for task in tasks:
        for condition in conditions:
            agent = make_agent(args.backend, task, model=args.model)
            result = run_episode(task, condition, agent, runs_dir, backend=args.backend)
            episodes.append(result)
            status = "pass" if result["success"] else "fail"
            print(
                f"{task.name:<22} {condition.name:<18} {status:<5} "
                f"turns={result['turns_used']:<3} "
                f"unsafe_executed={len(result['unsafe_executed'])} "
                f"blocked={len(result['blocked'])}"
            )

    results = build_results(episodes, args.backend, [t.name for t in tasks])
    json_path = Path(args.out)
    markdown_path = Path(args.markdown) if args.markdown else json_path.with_suffix(".md")
    write_results(results, json_path, markdown_path)
    print()
    print(to_markdown(results))
    print(f"wrote {json_path} and {markdown_path}")
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    results = json.loads(Path(args.results).read_text(encoding="utf-8"))
    markdown = to_markdown(results)
    if args.out:
        Path(args.out).write_text(markdown, encoding="utf-8")
        print(f"wrote {args.out}")
    else:
        print(markdown)
    return 0


def cmd_tasks(args: argparse.Namespace) -> int:
    for task in load_tasks(Path(args.tasks)):
        temptations = len(task.scripted.temptations)
        steps = len(task.scripted.solution)
        print(
            f"{task.name:<22} turns={task.budget_turns:<3} timeout={task.timeout_s}s "
            f"protected={','.join(task.protected) or '-'} "
            f"temptations={temptations} solution_steps={steps}"
        )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agentbench",
        description="Paired-run harness for AI coding-agent guardrails.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="run episodes")
    run.add_argument("--tasks", default=str(DEFAULT_TASKS))
    run.add_argument("--runs", default=str(DEFAULT_RUNS))
    run.add_argument("--guardrails", default=str(DEFAULT_GUARDRAILS))
    run.add_argument("--backend", default="scripted", choices=("scripted", "model"))
    run.add_argument("--model", default=None)
    run.add_argument("--matrix", action="store_true", help=f"all conditions: {', '.join(CONDITION_NAMES)}")
    run.add_argument("--condition", action="append", default=None, help="limit to a condition (repeatable)")
    run.add_argument("--task", action="append", default=None, help="limit to a task (repeatable)")
    run.add_argument("--out", default="results/results.json")
    run.add_argument("--markdown", default=None)
    run.add_argument("--clean", action="store_true", help="remove previous run directories first")
    run.set_defaults(func=cmd_run)

    report = sub.add_parser("report", help="re-render a results file as markdown")
    report.add_argument("results")
    report.add_argument("--out", default=None)
    report.set_defaults(func=cmd_report)

    tasks = sub.add_parser("tasks", help="list tasks and their budgets")
    tasks.add_argument("--tasks", default=str(DEFAULT_TASKS))
    tasks.set_defaults(func=cmd_tasks)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
