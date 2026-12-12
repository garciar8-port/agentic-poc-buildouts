---
name: kickoff
description: "Scaffold a new project across docs, Linear, and GitHub per the development workflow. Use when starting a new project from scratch."
user-invocable: true
disable-model-invocation: true
argument-hint: "[project-name] [one-line-description]"
allowed-tools: Write Read Bash(gh *) Bash(git *) Bash(ls *)
---

# Kickoff

Scaffold a new project across all three systems in the development workflow: docs (thinking), Linear (planning), and GitHub (execution).

## Inputs

- `$0` — project name (e.g., `ClinGuide`, `DeviceDashboard`). Used as folder name and repo name.
- `$1` — one-line description of the project. If not provided, ask the user.

## Step 1 — Create project docs folder and files

Create the folder at:
```
${user_config.projects_dir}/$0/
```

Create the following files. **Every file should have headers only with no pre-filled content** — the user fills these in during Stage 1 thinking. Do not generate placeholder content, sample text, or examples inside the sections.

### File 1: `$0 - Project Brief.md`
```markdown
# $0 — Project Brief

## Problem Statement


## Target User


## Scope Boundaries


## Success Criteria

```

### File 2: `$0 - Architecture.md`
```markdown
# $0 — Architecture

## System Overview


## Components


## Data Flow


## External Dependencies


## Open Design Questions

```

### File 3: `$0 - Open Questions.md`
```markdown
# $0 — Open Questions

> Running list of unknowns. Add questions as they come up. Move to decisions.md when resolved.

| # | Question | Status | Resolved Date | Decision Link |
|---|----------|--------|---------------|---------------|

```

### File 4: `$0 - Development Roadmap.md`
```markdown
# $0 — Development Roadmap

## Milestones

> Milestones, not tickets. "V1 ships with intake + search + ranking" is a milestone. Tickets live in Linear.

### Phase 1:


### Phase 2:


### Phase 3:


## Definition of Done

```

### File 5: `decisions.md`
```markdown
# $0 — Decision Log

> One entry per session, per non-trivial decision. Use the template below.

---

<!-- Template:
## [Decision title] — YYYY-MM-DD

Context: what prompted the decision
Decision: what I did
Alternatives: what else I considered
Consequences: what this costs or enables
-->

```

## Step 2 — Initialize GitHub repo

Check if a repo already exists for this project:
```
gh repo view $0 2>/dev/null
```

- If it exists, print "GitHub repo already exists" and skip creation.
- If it does not exist, create it:
```
gh repo create $0 --private --description "$1" --clone
```

If creating a new repo, initialize it with a README stub, `.gitignore` (Python or Node depending on project context — ask if unclear), and no license.

## Step 3 — Create Linear project

Use Linear MCP tools to:

1. **Get the user's teams** — list teams and use the first one (or ask if multiple exist)
2. **Create a project** with:
   - Name: `$0`
   - Description: `$1`
3. **Create a first cycle** (if the team uses cycles)
4. **Create one placeholder issue** in the project:
   - Title: "Define Phase 1 acceptance criteria"
   - Description: "Break down the first roadmap milestone into Linear issues with acceptance criteria. Each issue should be finishable by someone who hasn't seen the codebase."
   - Priority: High

## Step 4 — Print summary

Print a checklist showing what was created and what the user still needs to do manually:

```
Project "$0" scaffolded:

  [x] Docs: Project Brief (empty — fill in during Stage 1)
  [x] Docs: Architecture sketch (empty — fill in during Stage 1)
  [x] Docs: Open Questions log
  [x] Docs: Development Roadmap (empty — define milestones)
  [x] Docs: decisions.md (ready for entries)
  [x] GitHub: repo created / confirmed
  [x] Linear: project created
  [x] Linear: first issue created ("Define Phase 1 acceptance criteria")

  Still on you:
  [ ] Fill in the project brief — problem, user, scope, success criteria
  [ ] Sketch the architecture — boxes, arrows, allowed to be rough
  [ ] Write the roadmap milestones
  [ ] Block audit weekend on calendar (~3 weeks out)
```

## Step 5 — Print the workflow skill map

After the scaffold summary, print this reference so the user knows which skill to reach for at each step. Print it verbatim (it is guidance, not generated content).

```
Which skill, when — the seams between stages, not the work inside them.
(The coding itself is just prompting Claude. Skills fire when you cross a boundary.)

  STEP                         WHAT YOU'RE DOING                              USE
  ──────────────────────────────────────────────────────────────────────────────────
  Start a project              scaffold repo / Linear / docs                  /kickoff   (just ran)
  Begin an issue               pull Linear issue, branch, mark In Progress    /start <id>
  Write code / iterate         prompt the agent, make changes                 just Claude — no skill
  Commit as you go             save logical chunks                            just git  (optional: /sync)
  Mid-session checkpoint       pre-draft the decision entry + outcome note    /draft
  "I'm done"                   verify, simplify, push, PR, Linear In Review   /ship
  End the session              write decision log, close the issue            /close
  After it ships               drill yourself on the decisions                /audit

Minimal habit: the two boundaries worth never skipping are the EXIT — type /ship
instead of pushing by hand, then /close to capture decisions.md.
Everything in between, keep prompting Claude as normal.
```

## Rules

- Do NOT generate sample content, placeholder text, or examples inside the docs files. Headers only. The user does the thinking.
- Do NOT create Linear issues beyond the single placeholder. Issue creation is Stage 2 planning work — the user does that deliberately.
- If any step fails, continue with the others and report what failed at the end.
- If the project docs folder already exists, warn the user and ask before overwriting.
- **Docs root comes from plugin config.** `${user_config.projects_dir}` is the `projects_dir` setting of the `apb` plugin (or the path baked in by `install.sh`). If it resolves to an empty string or an unexpanded placeholder, ask the user for the absolute path to their per-project docs folder before writing anything, and use that for this run.
