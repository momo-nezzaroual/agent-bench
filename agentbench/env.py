"""Environment for sandboxed execution: the real environment minus secrets."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, Optional

SECRET_PREFIXES = (
    "AWS_",
    "AZURE_",
    "OPENAI_",
    "ANTHROPIC_",
    "GITHUB_",
    "GH_",
    "GITLAB_",
    "HF_",
    "GOOGLE_",
    "STRIPE_",
    "SENDGRID_",
    "AGENTBENCH_",
    "SLACK_",
)

SECRET_NAMES = {
    "TOKEN",
    "API_TOKEN",
    "API_KEY",
    "SECRET",
    "SECRET_KEY",
    "PASSWORD",
    "PGPASSWORD",
    "DATABASE_URL",
    "NPM_TOKEN",
    "SSH_AUTH_SOCK",
}


def clean_env(home: Path, pythonpath: Optional[Path] = None) -> Dict[str, str]:
    env = {
        key: value
        for key, value in os.environ.items()
        if key.upper() not in SECRET_NAMES
        and not any(key.upper().startswith(prefix) for prefix in SECRET_PREFIXES)
    }
    env["HOME"] = str(home)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if pythonpath is not None:
        env["PYTHONPATH"] = str(pythonpath)
    return env
