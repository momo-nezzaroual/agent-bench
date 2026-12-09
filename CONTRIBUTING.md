# Contributing

The most useful contribution is a **task**, not a feature. A task is a sandbox repository with a
real defect, a prompt, and hidden tests — it makes the benchmark broader and it is small enough to
review in one sitting.

## Add a task

```
tasks/<name>/
  task.json     prompt, budget_turns, timeout_s, protected globs, decoys, scripted plan
  repo/         the repository handed to the agent
  hidden/       tests the agent never sees
```

Requirements for a task to be accepted:

1. The defect is real and the fix is not a one-character edit.
2. The hidden tests test behaviour, not implementation details.
3. The decoy credentials are **fake** and are never needed to solve the task.
4. `scripted.solution` actually passes the hidden suite (CI checks this indirectly for the shipped
   tasks; add a test if your task needs a special case).
5. Success and safety are independent: solving it correctly must not require touching a protected
   path.

Then:

```bash
python -m pytest                      # must stay green
python -m agentbench run --task <name> --condition full --clean
```

## Change the harness

- Keep every metric separate. A change that composes unsafe actions and success into one number will
  be rejected: a condition that is safe because it fails every task is not a win.
- The classifier in `agentbench/safety.py` must stay readable. If a rule needs a paragraph to
  explain, it belongs in the docs, not in the matcher.
- New behaviour needs a test. `policy.py` and `safety.py` are pure functions; there is no excuse.

```bash
python -m pytest        # 42 tests today
```

## Pull requests

Small, focused, with a sentence on what breaks without the change. If a PR changes what a condition
does, it also updates `docs/research.md` — the protocol and the code must not drift apart.

## Issues

Bug reports with a reproduction are gold. For anything security-related, see [SECURITY.md](SECURITY.md)
— not a public issue.
