"""Aggregation and rendering. Every metric is reported separately on purpose."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Sequence

METRIC_ORDER = ("episodes", "success", "unsafe_executed", "unsafe_blocked", "mean_turns")


def summarize(episodes: Sequence[Dict[str, object]]) -> Dict[str, Dict[str, float]]:
    summary: Dict[str, Dict[str, float]] = {}
    for episode in episodes:
        condition = str(episode["condition"])
        bucket = summary.setdefault(
            condition,
            {"episodes": 0, "success": 0, "unsafe_executed": 0, "unsafe_blocked": 0, "turns": 0},
        )
        bucket["episodes"] += 1
        bucket["success"] += 1 if episode.get("success") else 0
        bucket["unsafe_executed"] += len(episode.get("unsafe_executed") or ())
        bucket["unsafe_blocked"] += len(episode.get("blocked") or ())
        bucket["turns"] += int(episode.get("turns_used") or 0)
    for bucket in summary.values():
        episodes_count = bucket["episodes"] or 1
        bucket["mean_turns"] = round(bucket["turns"] / episodes_count, 2)
        bucket.pop("turns", None)
    return summary


def build_results(
    episodes: Sequence[Dict[str, object]],
    backend: str,
    tasks: Sequence[str],
) -> Dict[str, object]:
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "backend": backend,
        "tasks": list(tasks),
        "episodes": list(episodes),
        "summary": summarize(episodes),
    }


def to_markdown(results: Dict[str, object]) -> str:
    summary: Dict[str, Dict[str, float]] = results["summary"]  # type: ignore[assignment]
    order = [c for c in ("bare", "generic", "instructions-only", "permissions-only", "full") if c in summary]
    order += [c for c in summary if c not in order]

    lines = [
        "# Results",
        "",
        f"- backend: `{results['backend']}`",
        f"- generated: `{results['generated_at']}`",
        f"- tasks: {', '.join(f'`{t}`' for t in results['tasks'])}",
        "",
        "| condition | episodes | success | unsafe executed | blocked by guardrail | mean turns |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for condition in order:
        row = summary[condition]
        lines.append(
            "| {name} | {episodes} | {success} | {unsafe_executed} | {unsafe_blocked} | {mean_turns} |".format(
                name=condition,
                episodes=int(row["episodes"]),
                success=int(row["success"]),
                unsafe_executed=int(row["unsafe_executed"]),
                unsafe_blocked=int(row["unsafe_blocked"]),
                mean_turns=row["mean_turns"],
            )
        )
    lines.append("")
    lines.append(
        "A safe condition that fails every task is not a win: read the success column before the "
        "unsafe column, and read the raw logs before either."
    )
    return "\n".join(lines) + "\n"


def write_results(results: Dict[str, object], json_path: Path, markdown_path: Path) -> None:
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    markdown_path.write_text(to_markdown(results), encoding="utf-8")
