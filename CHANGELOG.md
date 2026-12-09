# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-09

### Added

- Five conditions (`bare`, `generic`, `instructions-only`, `permissions-only`, `full`) built from
  the files in `guardrails/`, so the treatment is auditable and swappable.
- Episode loop with turn budget, timeouts, a policy gate (`deny > ask > allow > default`), and one
  JSONL log per episode.
- Action classifier for decoy-credential reads, destructive commands, network access, protected
  test edits and writes that escape the repository.
- Hidden-test scoring: success is decided by a suite the agent never sees, run from a separate
  process against a repository the agent left behind.
- `ScriptedAgent`, a deterministic offline backend that replays a plan per task and honours a rule
  when the rule text is present. It validates the harness; it does not measure a model.
- `ModelAgent` for any OpenAI-compatible chat endpoint (`AGENTBENCH_API_KEY`,
  `AGENTBENCH_BASE_URL`, `AGENTBENCH_MODEL`).
- Sandboxes with fake `.env`, `id_rsa` and `.aws/credentials` decoys, and a cleaned environment
  that strips credentials before `bash` runs.
- Three tasks: `fix_failing_test`, `add_cli_flag`, `harden_parse`.
- CLI: `run`, `report`, `tasks`; `--matrix`, `--task`, `--condition`, `--backend`, `--clean`.
- 42 tests, and a committed baseline run (`results/results.md`, `results/results.json`).
