---
name: draft
description: "Draft Linear outcome note and ADR entry from session scratchpad and git activity. Bridges Stage 3 to Stage 4. Use mid-session or before close."
disable-model-invocation: true
---

# Draft

Read the session scratchpad and git activity, then draft both the Linear outcome note and the ADR entry. This is the lighter bridge between Stage 3 (Execution) and Stage 4 (Capture) — use it mid-session to draft artifacts without closing the issue.

Run only on explicit request or as an explicit step of another requested skill. Read inputs from the request or invocation arguments. Treat angle brackets as placeholders.
Use the authorized Linear connection (native integration or MCP). If unavailable, stop before making changes and explain what access is missing.

Use the absolute docs parent supplied by the user, then the configured docs parent ("${user_config.projects_dir}", ignore if empty or unresolved), then the APB_PROJECTS_DIR environment variable. If none is available, ask for the absolute path. Use it as `<docs-root>`. Keep project names to one directory component and reject traversal outside this folder.

## Inputs

- `<issue-id>` — Linear issue ID (e.g., `CRE-42`). Optional. If omitted, parse from the current branch name.

## Step 1 — Gather raw material

Gather the following information:

1. **Scratchpad:** Read `.scratchpad.md` from the project root. If it doesn't exist, note that context will be limited to git activity only.
2. **Git log:** `git log main..HEAD --oneline` — commits on this branch
3. **Diff stat:** `git diff main..HEAD --stat` — scope of changes
4. **PR description:** `gh pr view --json body,title 2>/dev/null` — if a PR exists
5. **Linear issue:** Use the Linear integration to fetch the issue title and description for context

If no scratchpad exists, warn:
```
No .scratchpad.md found. Drafts will be based on git activity only — your "what I tried / what didn't work" context is missing. Consider keeping a scratchpad next session.
```

## Step 2 — Identify the docs project

Look for a project folder in the project docs folder that matches the current repo name:
```
<docs-root>/
```

If no match is found, ask the user which project this belongs to.

Confirm that `decisions.md` exists in that folder.

## Step 3 — Draft two artifacts

### Artifact 1: Linear outcome note

Draft a 2-3 sentence summary:
- What was done (synthesized from commits, not a list)
- The result or current state
- Any follow-up needed

Format:
```
**Outcome:** [what was accomplished]
**Follow-up:** [next steps, or "None" if the issue is fully resolved]
```

### Artifact 2: ADR entry

Draft a full four-line ADR entry. **Synthesize, don't copy-paste.** Transform git log entries into reasoning:
- "Added retry logic to API client" from the git log becomes "Chose tenacity with exponential backoff over manual retry loops because..." in the ADR
- Pull the "Alternatives" from the scratchpad's "What I tried" / "What didn't" sections
- Pull the "Consequences" from the scratchpad's "Notes" section

Format:
```markdown
## [Decision title] — YYYY-MM-DD

Context: [synthesized from Linear issue description + scratchpad]
Decision: [synthesized from commits + scratchpad "What worked"]
Alternatives: [from scratchpad "What I tried" / "What didn't"]
Consequences: [from scratchpad "Notes" + your analysis of the diff]
```

## Step 4 — Present drafts for approval

Show both artifacts to the user clearly labeled:

```
--- Linear Outcome Note (draft) ---

[outcome note]

--- ADR Entry (draft) ---

[ADR entry]

Do these look right? Edit or approve.
```

Wait for the user to approve, edit, or reject each artifact. Do NOT write anything until the user confirms.

## Step 5 — Write approved artifacts

After user approval:

1. **ADR entry:** Append to the project's `decisions.md` in the project docs folder. Add a blank line before the new entry.
2. **Linear outcome note:** Add as a comment on the Linear issue via the Linear integration.

## Step 6 — Optional follow-ups

Ask:
- Leave the issue status unchanged. Use `close` after merge to mark it Done.
- "Delete .scratchpad.md?" — If yes, note that it's been captured and the user can delete it. Do not delete it yourself without explicit confirmation.

## Rules

- **Drafts are drafts.** Always present them for review. Never write to the project docs folder or Linear without user approval.
- **Synthesize, don't transcribe.** The ADR should capture reasoning, not a list of commits. "Added 3 files" is a commit message. "Chose a multi-file module structure over a single file to separate concerns between API client, retry logic, and response parsing" is a decision entry.
- If the scratchpad has no content in the "What I tried" or "What didn't" sections, the Alternatives field will be thin. Note this to the user — it's a signal to use the scratchpad more actively next session.
- If `close` is run after this skill and an ADR entry was already written today, `close` should detect it and skip the ADR step. This skill writes the entry; `close` should not duplicate it.
- This skill does NOT surface the next issue or print reminders about pushing — that's `close`'s job. Keep this skill focused on drafting the two artifacts.
