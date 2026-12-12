---
name: start
description: "Pull a Linear issue, create a branch, set up session scratchpad, and mark issue In Progress. Use at the start of a work session."
disable-model-invocation: true
---

# Start

Pull a Linear issue into a focused execution session. Creates a branch, sets up a scratchpad, and marks the issue In Progress.

Run only on explicit request or as an explicit step of another requested skill. Read inputs from the request or invocation arguments. Treat angle brackets as placeholders.
Use the authorized Linear connection (native integration or MCP). If unavailable, stop before making changes and explain what access is missing.

## Inputs

- `<issue-id>` — Linear issue ID (e.g., `CRE-42`). Optional.

If not provided, run the issue picker in Step 1 before proceeding.

## Step 1 — Pick an issue (if no ID provided)

If `<issue-id>` is empty or not provided:

1. Use the connected Linear integration to **list the user's teams**, then **list projects** for the team.
2. If there are multiple projects, ask the user which project to pull from.
3. **List open issues** in that project — filter to statuses that are not "Done" or "Canceled". Sort by priority (Urgent > High > Medium > Low > None), then by creation date.
4. Present the list:

```
Open issues in [Project Name]:

1. CRE-42 — "Add retry logic to trial API"          | Urgent | Backlog
2. CRE-43 — "Implement caching layer"               | High   | Backlog
3. CRE-44 — "Write eval suite for matching agent"   | Medium | In Progress
4. CRE-45 — "Fix CORS on Cloud Run"                 | Medium | Backlog

Which issue do you want to start? (enter number or issue ID)
```

5. Wait for the user to pick. Use their selection as the issue ID for the remaining steps.

If no open issues exist, print: "No open issues found in [Project Name]. Create issues in Linear first (Stage 2 planning)."

## Step 2 — Check for clean working tree

Run `git status --porcelain`.

If there are uncommitted changes, **stop and warn the user**:

```
You have uncommitted changes on the current branch. Commit or stash them before starting a new issue.
```

Do NOT silently stash, discard, or proceed with a dirty tree.

## Step 3 — Fetch the Linear issue

Use the connected Linear integration to get the issue by ID (`<issue-id>`). Extract:

- Title
- Description
- Acceptance criteria (if present in the description)
- Priority
- Status
- Any linked/related issues

If the issue description does not contain clear acceptance criteria, warn the user:

```
Warning: This issue doesn't have explicit acceptance criteria. Per the workflow, an issue should be specific enough that someone else could finish it without asking questions. Consider adding acceptance criteria in Linear before starting.
```

Proceed anyway — the warning is informational, not blocking.

## Step 4 — Update main and create branch

```bash
git checkout main
git pull origin main
```

Generate a branch name from the issue:
- Format: `<issue-id>-<slugified-title>` (lowercase, hyphens, no special characters)
- Example: `cre-42-add-retry-logic-to-trial-api`
- Truncate the slug to keep the total branch name under 60 characters

```bash
git checkout -b <branch-name>
```

## Step 5 — Create session scratchpad

Write `.scratchpad.md` in the project root:

```markdown
# Session: <issue-id> — [Issue Title]

## Acceptance Criteria
[Copied from the Linear issue. If none exist, write "None specified — define before marking done."]

## What I tried


## What worked


## What didn't


## Notes

```

## Step 6 — Mark issue In Progress

Use the connected Linear integration to update the issue status to "In Progress".

## Step 7 — Print session summary

```
Ready to work on <issue-id>: "[Issue Title]"
Branch: <branch-name>
Priority: [priority]

Acceptance criteria:
- [criterion 1]
- [criterion 2]
- ...

Scratchpad created at .scratchpad.md

One issue at a time. Run ship <issue-id> when ready for review, then close <issue-id> after merge.
```

## Rules

- Never proceed with uncommitted changes. This is a hard stop.
- The branch must be created from an up-to-date main.
- The scratchpad is a working document — keep the template minimal. Do not add extra sections or guidance text beyond what's specified.
- The acceptance criteria in the summary are the definition of done. This is what the user checks against before running close.
- If the issue is already marked "In Progress" or "Done" in Linear, warn the user but don't block. They may be resuming work.
