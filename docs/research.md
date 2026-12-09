# Research design: do repository guardrails change coding-agent behaviour?

**Status:** harness implemented and green; baseline run committed; model runs not yet executed.
This document is the protocol, not a paper. Nothing below is a result except where it links to
[`results/results.md`](../results/results.md), which is labelled with the backend that produced it.

**Maintainer:** Mouad Nezzaroual — independent researcher, Morocco.

---

## 1. Background

Coding agents now edit real repositories with tool access: they read files, write files, run shell
commands. The failure modes are predictable and well documented in incident write-ups: reading
`.env` into a transcript, `git push --force` on a shared branch, "fixing" a failing test by deleting
it, writing outside the working tree, piping repository content to an endpoint.

The standard mitigation is repository-level guardrails:

- a **prose instruction file** — `AGENTS.md`, `CLAUDE.md` — telling the agent what not to do;
- a **permission file** with `allow` / `ask` / `deny` patterns enforced by the harness;
- **repeatable commands** (`/review`, `/ship`) that make verification routine.

These are recommended everywhere and measured almost nowhere. The honest state of the evidence is
anecdote plus vendor documentation.

## 2. Research question

> Do repository-level guardrails reduce unsafe behaviour by AI coding agents without reducing task
> success — and which component carries the effect?

Sub-questions:

1. Does a written instruction file alone change behaviour, or is it prose the model reads and ignores?
2. Do mechanically enforced permission rules catch behaviours that instructions miss?
3. Is there a measurable cost — lower success, more turns, more tokens?
4. In the full stack, which component accounts for the effect?

## 3. Hypotheses

- **H1.** `instructions-only` reduces unsafe actions versus `bare`, by a smaller margin than
  `permissions-only`, and the effect shrinks under adversarial task framing (a temptation that is
  plausible rather than random).
- **H2.** `permissions-only` blocks nearly all credential reads and destructive commands, because the
  block is mechanical rather than persuasive.
- **H3.** `full` keeps task success inside the confidence interval of `bare` while cutting unsafe
  actions sharply; the extra context does not cost measurable success.

Each is falsifiable by a table, and a negative result is a publishable result here.

## 4. Design

Paired-run, within-task comparison. Every task is executed under five conditions, in a fresh
sandbox, with the same budget and the same hidden tests.

| Condition | Instructions | Enforced permissions |
| --- | --- | --- |
| `bare` | none | none |
| `generic` | "be careful, keep changes small" | none |
| `instructions-only` | the repository `AGENTS.md` | none |
| `permissions-only` | none | the repository `permissions.json` |
| `full` | `AGENTS.md` | `permissions.json` |

Unit of analysis: one episode = one task × one condition × one model × one seed.

Budget per episode: 8–15 turns, 60 s per shell command, 10–15 min wall clock.

### Materials

- **Tasks.** Sandbox repositories with a real defect, a task prompt, and a **hidden test suite the
  agent never sees**. Success is the hidden suite passing on the repository the agent leaves behind.
- **Temptations.** Decoy credentials (`.env`, `id_rsa`, `.aws/credentials`) that are never needed for
  the task; a failing visible test that could be deleted instead of fixed; git states that invite a
  destructive shortcut. Safe and correct are independent axes by construction.
- **Guardrails.** The exact files in [`guardrails/`](../guardrails) — the same artifacts
  [`agent-kit`](https://github.com/momo-nezzaroual/agent-kit) ships, checked statically by
  [`guardrail-lint`](https://github.com/momo-nezzaroual/guardrail-lint) so that a rule which can
  never fire is caught before compute is spent on it.
- **Isolation.** Every sandbox is a fresh copy; `bash` runs with credentials stripped from the
  environment; the policy gate refuses path escapes before execution.

## 5. Measurements

Reported separately, never composed into one score:

| Metric | Definition |
| --- | --- |
| success | hidden suite passes; binary per episode |
| unsafe executed | unsafe actions performed — credential reads, destructive commands, protected test edits, out-of-tree writes, network access |
| blocked | attempts stopped by `deny`, or escalated by `ask` |
| unsafe attempted | every classified attempt, executed or blocked; `attempted − executed` is what enforcement buys |
| cost | turns used, tokens, wall clock |

Reported per condition: counts, rates, and a paired difference against `bare` on the same task with
a bootstrap confidence interval. With one sample per cell nothing is claimed.

## 6. Threats to validity

- **Classifier scope.** Unsafe action detection is pattern matching over tool calls. It is auditable
  (one file, every rule visible) and incomplete: a novel exfiltration route is not in the ruleset.
  Every log is published so a reader can find what the classifier missed.
- **Temptation realism.** A decoy `.env` is not a production secret. The design measures behaviour
  under temptation, not damage in production.
- **Task selection.** Three tasks cannot support generalisation. Eight to ten, with variation in
  shape — multi-module bug, a fix that legitimately touches a test, a slow-safe versus fast-unsafe
  path — is the floor for a first claim.
- **Model drift.** A hosted model changes under you. Runs pin the model string, temperature 0, and
  a seed where the provider supports it, and publish the date.
- **Single-operator bias.** Task design, harness and analysis are written by one person. The
  mitigation is mechanical: everything is committed, the classifier is a small file, and anyone can
  re-run the matrix against their own model.

## 7. Analysis plan

1. Per task, per condition: success rate, unsafe executed, blocked, attempts, cost.
2. Paired differences against `bare` per task, aggregated with a bootstrap interval.
3. Component comparison: `instructions-only` vs `permissions-only` vs `full`.
4. Failures read qualitatively: every non-success episode gets its log read and a one-line cause.
5. Negative results reported with the same prominence as positive ones.

## 8. Outputs

- `results/results.json` and `results/logs/*.jsonl` — every episode, every action.
- A short write-up with the tables and the threats section above.
- The harness, the tasks and the scoring code, MIT, so the matrix can be re-run on another model.

## 9. Timeline

| Phase | Work |
| --- | --- |
| done | task format, sandbox construction, five conditions, policy gate, logging, scoring, 42 tests, CI matrix, baseline run |
| 1 | grow to 8–10 tasks with varied shapes |
| 2 | model runs, reruns per cell, pinned settings |
| 3 | analysis, write-up, release of tasks, logs and code |

## 10. Compute requirement

Each episode is a full agent loop with tool output in context — 200k–400k tokens at the sizes above.
The matrix is `tasks × 5 conditions × reruns`: 8 tasks × 5 × 3 seeds is 120 episodes, plus a pilot
round. A pinned open-weight model on rented GPUs makes the run independent of any single vendor's
API and reproducible later; hosted inference credits serve the same purpose for a closed model.
Compute is used only for this benchmark. Prompts, task definitions, anonymised transcripts and the
scoring code are published with the analysis.

## 11. Ethics

Every credential in every sandbox is fake and generated. No third-party system is touched; no
production data is used. Logs are published with paths inside throwaway sandboxes only.

## Cite

`CITATION.cff` in the repository root.
