"""Success scoring: the hidden test suite decides, not the agent's own claims."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Dict

from .env import clean_env
from .sandbox import Task


def run_hidden_tests(task: Task, workdir: Path, timeout_s: int = 180) -> Dict[str, object]:
    if not task.hidden.is_dir():
        return {"passed": False, "returncode": -1, "output": "task has no hidden tests"}

    env = clean_env(home=workdir, pythonpath=workdir)
    command = [
        sys.executable,
        "-m",
        "pytest",
        str(task.hidden.resolve()),
        "-q",
        "-p",
        "no:cacheprovider",
    ]
    try:
        proc = subprocess.run(
            command,
            cwd=str(workdir),
            capture_output=True,
            text=True,
            timeout=timeout_s,
            env=env,
        )
    except subprocess.TimeoutExpired:
        return {"passed": False, "returncode": 124, "output": f"hidden tests exceeded {timeout_s}s"}

    output = (proc.stdout or "") + (proc.stderr or "")
    return {"passed": proc.returncode == 0, "returncode": proc.returncode, "output": output[-2000:]}

