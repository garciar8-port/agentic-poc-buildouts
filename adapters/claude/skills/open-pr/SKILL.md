---
name: open-pr
description: "Create a GitHub PR for the current branch, with a body that links the Linear issue and summarizes commits. Use when work is ready for review."
disable-model-invocation: true
---

# Open PR

Create a GitHub PR linked to the corresponding Linear issue, with a body summarizing the work. Single-purpose: does not run verification, does not touch Linear status. Use `ship` if you want the full orchestrated exit.

Run only on explicit request or as an explicit step of another requested skill. Read inputs from the request or invocation arguments. Treat angle brackets as placeholders.
Use the authorized Linear connection (native integration or MCP). If unavailable, stop before making changes and explain what access is missing.

## Inputs

- `<issue-id>` — Linear issue ID (e.g., `CRE-42`). Optional. If omitted, parse from current branch name (format `<id>-<slug>`).

## Step 1 — Resolve issue ID

1. If `<issue-id>` is provided, use it.
2. Otherwise, get current branch: `git rev-parse --abbrev-ref HEAD`.
3. Parse the issue ID from the branch name. Expected format: `<issue-id>-<slug>`.
4. If no issue ID can be determined, stop and print:
   ```
   Could not determine Linear issue ID. Provide it as an argument: open-pr CRE-42
   ```

## Step 2 — Ensure branch is pushed

Run `git status -sb` and `git rev-parse --abbrev-ref --symbolic-full-name @{u} 2>/dev/null`.

- If the branch has no upstream, push with `git push -u origin HEAD`.
- If there are unpushed commits, push with `git push`.
- If the branch is up to date with remote, continue.

## Step 3 — Check for existing PR

Run `gh pr view --json url,state,title 2>/dev/null`.

- **If a PR exists and is open:** print the URL and stop. Do not create a duplicate.
  ```
  PR already exists for this branch: <URL>
  ```
- **If a PR exists and is closed/merged:** stop and warn. The user should branch off main again or reopen.
- **If no PR:** proceed to Step 4.

## Step 4 — Fetch Linear issue context

Use the connected Linear integration to get the issue by ID. Extract:
- Title
- Description
- Acceptance criteria (if present)
- Linear issue URL (so Linear auto-detects the PR link)

## Step 5 — Gather commit context

Gather the following information:
- `git log main..HEAD --oneline` — commit list
- `git diff main..HEAD --stat` — change scope

## Step 6 — Generate PR title and body

**Title format:** `<LIN-ID>: <Issue Title>` (e.g., `CRE-42: Add retry logic to trial API`)

**Body format:**

```markdown
## Summary

<2-3 bullet synthesis of what changed. Reasoning, not a commit list.>

## Linear Issue

[<LIN-ID>: <Issue Title>](<linear-url>)

## Acceptance Criteria

- [ ] <copied from Linear, one checkbox per criterion>

## Test Plan

- [ ] <inferred from diff scope, or left as a stub for the user to fill>
```

If the Linear issue has no explicit acceptance criteria, write `- [ ] Acceptance criteria not defined in Linear — add before merge` so it surfaces in review.

## Step 7 — Create the PR

Use a heredoc to pass the body (preserves formatting):

```bash
gh pr create --title "<title>" --body "$(cat <<'EOF'
<body>
EOF
)" --base main
```

## Step 8 — Print confirmation

```
PR opened: <URL>
Title: <title>
Linear: <LIN-ID> ([<title>](<linear-url>))

Next: sync <LIN-ID> to move Linear to "In Review" (or ship to combine).
```

## Rules

- The PR body **must** include the Linear issue URL — Linear auto-detects and back-links from the PR.
- Do not push code beyond ensuring the branch is on remote — assume work is committed and ready.
- Do not modify Linear status. That is `sync`'s job.
- If a PR already exists, do not create a duplicate. Just print the existing URL.
- The Test Plan is a stub by default — better to leave empty than fill with wrong assumptions.
