<!-- Fill in what applies and delete what does not. -->

## What this changes

<!-- One or two sentences: the behaviour before, and the behaviour after. -->

## Why

<!-- The issue or the reasoning behind the change. Write "Fixes #12" when the pull request closes an issue. -->

## How it was checked

<!-- The commands you ran and what they printed, for example: -->

```
python -m pytest -q
python -m agentbench run --matrix --clean
```

- [ ] All tests pass locally
- [ ] `CHANGELOG.md` has an entry under `Unreleased`
- [ ] No task, guardrail file or example changed without re-running the baseline

<!-- A fresh run is compared with the committed results in `results/` on every push. If a change is
     meant to move those numbers, say so in this description and include the new `results/` files. -->
