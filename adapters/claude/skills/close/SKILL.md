---
name: close
description: "End-of-session capture routine. Writes ADR decision entry to the project docs folder, closes Linear issue with outcome note, surfaces next issue. Use at the end of every work session."
disable-model-invocation: true
---

# Close

End-of-session routine that closes the Stage 3 → Stage 4 loop. This is the step that compounds — do not skip it.

Run only on explicit request or as an explicit step of another requested skill. Read inputs from the request or invocation arguments. Treat angle brackets as placeholders.
Use the authorized Linear connection (native integration or MCP). If unavailable, stop before making changes and explain what access is missing.

Use the absolute docs parent supplied by the user, then the configured docs parent ("${user_config.projects_dir}", ignore if empty or unresolved), then the APB_PROJECTS_DIR environment variable. If none is available, ask for the absolute path. Use it as `<docs-root>`. Keep project names to one directory component and reject traversal outside this folder.

## Inputs

- `<issue-id>` — Linear issue ID (e.g., `CRE-42`). Optional. If omitted, infer from the current branch name.

## Step 1 — Gather context

Gather this session context:

1. **Current branch name:** `git rev-parse --abbrev-ref HEAD` — extract the issue ID if the branch follows `<id>-<slug>` format
2. **Commits on this branch:** `git log main..HEAD --oneline` — what changed
3. **Diff summary:** `git diff main..HEAD --stat` — scope of changes
4. **PR status:** `gh pr view --json url,state,title 2>/dev/null` — is there a PR open?
5. **Session scratchpad:** Read `.scratchpad.md` from the project root if it exists — what the user tried and learned

If no issue ID was provided and none can be parsed from the branch name, ask the user for it. Do not guess.

Confirm the PR belongs to this issue and is merged before closing. If the current branch does not identify the PR, ask for its URL and verify it with `gh pr view`. If it is still open or the merge cannot be confirmed, stop and offer to capture notes with `draft` instead.

## Step 2 — Identify the docs project

Determine which project this work belongs to. Check for a `decisions.md` in the project docs folder:
```
<docs-root>/
```

Look for a project folder that matches the repo name or ask the user which project this belongs to.

## Step 3 — ADR decision entry

Ask the user these four questions **one at a time**. For each, suggest a draft answer based on the git log and scratchpad, but let the user confirm or edit.

1. **Context:** What prompted this work? (draft from: Linear issue title + description)
2. **Decision:** What did you do? (draft from: commit messages summarized)
3. **Alternatives:** What else did you consider? (draft from: scratchpad "What I tried" section)
4. **Consequences:** What does this cost or enable? (draft from: scratchpad "Notes" section)

After the user confirms all four, append the entry to the project's `decisions.md`:

```markdown

## [Decision title derived from issue] — YYYY-MM-DD

Context: [user's answer]
Decision: [user's answer]
Alternatives: [user's answer]
Consequences: [user's answer]
```

Use today's date. Append — never overwrite the file.

## Step 4 — Update Linear

Using the connected Linear integration:

1. **Add a comment** to the issue with:
   - Outcome: 2-3 sentence summary of what was done
   - PR link (if one exists)
   - Key commits (top 3-5 one-liners from the log)
2. **Set status to "Done"**

## Step 5 — Surface next issue

Query the current Linear project for the next highest-priority issue that is not Done. Print it:

```
Next up: CRE-43 — "Add exponential backoff to trial search API"
Priority: High | Status: Backlog

Run start CRE-43 to begin.
```

If no issues remain, print: "All issues in the current cycle are done. Time for the audit — run audit [project-name]."

## Step 6 — Reminders

Check and remind:
- If there are unpushed commits: "You have unpushed commits. Push when ready."
- If the scratchpad exists: "Archive or delete .scratchpad.md — it's been captured."

## Rules

- The four ADR questions are **mandatory**. Do not skip or fully auto-fill them. The user's own words are the point of Stage 4.
- Present draft answers as suggestions the user can accept or edit — not as final text.
- The Linear outcome note should be concise: 2-3 sentences max. This is project-level truth, not a changelog.
- Append to `decisions.md`, never overwrite.
- If `draft` was already run this session and an ADR entry was written, detect it (check if the most recent entry in decisions.md is from today with a matching title) and skip Step 3. Confirm with the user: "It looks like you already captured a decision entry today — skip the ADR step?"
