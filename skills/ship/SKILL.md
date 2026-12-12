---
name: ship
description: "Orchestrated execution exit: verify, simplify, push, open PR, sync Linear to In Review. Use when work is ready for review."
user-invocable: true
disable-model-invocation: true
argument-hint: "[linear-issue-id]"
allowed-tools: Bash(git *) Bash(gh *) Read Edit Write
---

# Ship

The execution exit gate. Turns "I think I'm done" into a deterministic checklist: verify → simplify → push → open PR → sync Linear. Each sub-step is an independently usable skill — this one orchestrates them in order.

## Inputs

- `$0` — Linear issue ID. Optional. If omitted, parse from current branch name.

## Step 1 — Resolve issue ID

1. If `$0` is provided, use it.
2. Otherwise, get current branch: `git rev-parse --abbrev-ref HEAD`, parse issue ID from branch name.
3. If no issue ID can be determined, stop:
   ```
   Could not determine Linear issue ID. Provide it as an argument: /ship CRE-42
   ```

## Step 2 — Verify the change works

Check whether a `/verify` skill is available on this harness.

- **If it is**, invoke it via the Skill tool.
- **If it isn't**, verify directly: detect the project's own checks and run them — test, lint, typecheck, and build scripts from `package.json`, `Makefile`, `pyproject.toml` / `pytest`, `go test ./...`, `cargo test`, or whatever the repo uses. If the repo has no automated checks, ask the user what counts as verification for this change and run that.

- If verification reports failures, **stop** and print what's broken. Do not proceed to push or PR. Tell the user:
  ```
  Verification failed. Fix the failing checks before shipping. Re-run /ship when ready.
  ```
- If verification passes, continue.

## Step 3 — Quality review

Invoke the `/simplify` skill via the Skill tool.

- If it surfaces concrete issues (dead code, redundant abstractions, missed reuse), present them and ask the user:
  ```
  /simplify surfaced these issues:
  
  1. <issue>
  2. <issue>
  
  Address now (recommended), or ship as-is and address in follow-up? (fix/ship)
  ```
- If the user says "fix", stop so they can address. If "ship", continue with a note that simplify findings were acknowledged but deferred.

## Step 4 — Confirm clean working tree

Run `git status --porcelain`.

- If there are uncommitted changes, prompt the user:
  ```
  You have uncommitted changes:
  
  <list>
  
  Commit them before shipping? (yes/no/abort)
  ```
- If yes: ask for a commit message, run `git add -A && git commit -m "<msg>"`.
- If no: warn that uncommitted changes won't be in the PR, ask "Continue anyway?"
- If abort: stop.

## Step 5 — Push branch

Run `git push -u origin HEAD` (handles both first push and subsequent pushes — `-u` is idempotent).

## Step 6 — Open or update PR

Invoke the `/open-pr $0` skill via the Skill tool. It will:
- Detect an existing PR and skip creation if one is already open (returns existing URL)
- Create a new PR if none exists, linked to the Linear issue

If `/open-pr` aborts (e.g., a closed PR exists for this branch), stop and surface the error.

## Step 7 — Sync Linear

Invoke the `/sync $0` skill via the Skill tool. It will:
- Detect the open PR
- Move the Linear issue status to "In Review"
- Add a comment with the PR URL (skipped if already present)

## Step 8 — Print summary

```
Shipped <LIN-ID>:
  Verified:    pass
  Simplified:  <pass | issues acknowledged>
  Branch:      <branch-name> (pushed)
  PR:          <URL>
  Linear:      In Progress → In Review

Next: run /close <LIN-ID> after the PR merges.
```

## Rules

- **Verification failures are blocking.** Do not push, open PR, or sync Linear if `/verify` fails. This is the whole point of the gate.
- **Simplify findings are advisory but must be acknowledged.** Do not silently proceed past surfaced issues — present them and require an explicit "ship as-is" from the user.
- **Idempotent.** Re-running `/ship` after a PR already exists should be safe: `/open-pr` skips duplicate creation, `/sync` skips duplicate comments. The summary still prints correctly.
- **No silent commits.** Always ask before running `git commit` on the user's behalf, and always show what's being committed.
- Each sub-skill (`/verify`, `/simplify`, `/open-pr`, `/sync`) remains independently invokable. This skill just orchestrates them.
- Do NOT capture decisions or close the Linear issue. That is `/close`'s job, after the PR merges.
