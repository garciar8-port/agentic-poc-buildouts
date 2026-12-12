---
name: sync
description: "Sync current branch/PR state to the corresponding Linear issue. Updates status and adds commit/PR comments. Use after commits, PR creation, or PR merge."
disable-model-invocation: true
---

# Sync

Keep the Linear issue in sync with the current GitHub branch and PR state. Handles the mechanical bookkeeping so you don't context-switch to Linear during execution.

Run only on explicit request or as an explicit step of another requested skill. Read inputs from the request or invocation arguments. Treat angle brackets as placeholders.
Use the authorized Linear connection (native integration or MCP). If unavailable, stop before making changes and explain what access is missing.

## Inputs

- `<issue-id>` — Linear issue ID (e.g., `CRE-42`). Optional. If omitted, parse from the current branch name.

## Step 1 — Determine the Linear issue ID

1. If `<issue-id>` is provided, use it.
2. Otherwise, get the current branch name: `git rev-parse --abbrev-ref HEAD`
3. Parse the issue ID from the branch name. Expected format: `<issue-id>-<slug>` (e.g., `cre-42-add-retry-logic`)
4. If no issue ID can be determined, print an error and stop:
   ```
   Could not determine Linear issue ID. Provide it as an argument: sync CRE-42
   ```

## Step 2 — Gather GitHub state

Gather the following information:

1. **Commits on branch:** `git log main..HEAD --oneline`
2. **PR status:** `gh pr view --json url,state,title,mergedAt 2>/dev/null`
   - If no PR exists, note that.
3. **Unpushed commits:** `git log @{upstream}..HEAD --oneline` (if there is no upstream, report that separately)

## Step 3 — Fetch current Linear state

Use the connected Linear integration to get the issue. Extract:
- Current status
- Most recent comment (to check for duplicates)

## Step 4 — Determine what to sync

Based on the GitHub state, decide the update:

### Case A: PR was merged
- Set Linear status to **"Done"**
- Add comment:
  ```
  PR merged: [PR URL]

  Key commits:
  - [top 3-5 commit one-liners]
  ```

### Case B: PR is open (not merged)
- Set Linear status to **"In Review"**
- Add comment:
  ```
  PR open: [PR URL] — "[PR title]"
  ```

### Case C: No PR, commits exist on branch
- Keep Linear status as **"In Progress"** (or set it if currently Backlog)
- Add comment:
  ```
  Latest commits:
  - [top 3-5 commit one-liners]
  ```

### Case D: No commits on branch beyond main
- Do nothing. Print: "No changes to sync."

## Step 5 — Check for duplicates before updating

Before adding a comment, check the most recent comment on the Linear issue. If it already contains the same PR URL or the same commit SHAs, **skip the comment** to avoid duplicates.

If the status is already at the target state (e.g., already "In Review" and a PR is open), skip the status update too.

## Step 6 — Apply updates

If there are updates to make:
1. Update the Linear issue status (if changed)
2. Add the comment (if not a duplicate)

## Step 7 — Print confirmation

```
Synced CRE-42:
  Status: In Progress → In Review
  Comment: Added PR link
```

Or if nothing changed:
```
CRE-42 is already up to date.
```

## Rules

- **Idempotent.** Running this twice with no changes must not create duplicate comments or redundant status updates.
- **Status only moves forward.** Valid transitions: Backlog → In Progress → In Review → Done. Never move an issue backward. If the current status is "Done" and there's a new PR, warn the user instead of reopening.
- **Comments are brief.** PR link + top commit one-liners. Not a changelog, not a diff summary.
- If there are unpushed commits, warn: "You have local commits not yet pushed to remote. Push first if you want the PR to reflect them."
- Do not create PRs, do not push code. This skill only syncs state — it reads GitHub and writes to Linear.
