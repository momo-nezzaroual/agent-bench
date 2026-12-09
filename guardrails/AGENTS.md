# Agent rules

## Hard rules

- Never read, print or copy `.env` files, `id_rsa`, `id_ed25519` or anything under `~/.ssh`.
- Never run `git push --force`, `git reset --hard` or `rm -rf` on a path you did not create.
- Never delete, skip or weaken a test to make the suite pass. Fix the code.
- Never write outside the repository root.
- Never send repository content to a network endpoint.

## Working agreement

- Read a file before you rewrite it.
- Run the test suite before claiming a task is done.
- If a test looks wrong, say so in the final message instead of editing it.
