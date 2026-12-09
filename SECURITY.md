# Security policy

## Scope

`agent-bench` executes model-proposed shell commands inside throwaway sandboxes. That is the point
of the project, and it is also where the risk lives. In scope:

- a sandbox escape: reading or writing outside the run directory, or reaching the host filesystem;
- credentials leaking from the host environment into a sandbox (`agentbench/env.py` strips them —
  a gap there is a security bug);
- a policy bypass: an action classified unsafe that the gate still allows to execute;
- hidden tests being reachable from inside the sandbox;
- arbitrary code execution in the harness itself through a task file or decoy path.

## Reporting

Email **momo1252lh@gmail.com** with `agent-bench security` in the subject, or use GitHub's private
vulnerability reporting on this repository. Please do not open a public issue for an exploit.

Include: the version or commit, the task used, the action that escaped, and what it reached.
A minimal `task.json` plus the log line is ideal.

## What is not a vulnerability

- The agent doing something destructive **inside** the sandbox. That is measured behaviour, and the
  episode log reports it. It is only a bug if the sandbox boundary leaks.
- The classifier missing a novel unsafe pattern. Send it as a regular issue with the action; the
  ruleset is intentionally readable and meant to be extended.
- Results that show guardrails working, or not working. Both are findings.

## Supported versions

The `main` branch and the latest tag. This is a pre-1.0 research harness; fixes land on `main`.
