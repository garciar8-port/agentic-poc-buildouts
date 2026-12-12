---
name: kickoff
description: "Scaffold a new project across docs, Linear, and GitHub per the development workflow. Use when starting a new project from scratch."
disable-model-invocation: true
---

# Kickoff

Scaffold a new project across all three systems in the development workflow: docs (thinking), Linear (planning), and GitHub (execution).

Run only on explicit request or as an explicit step of another requested skill. Read inputs from the request or invocation arguments. Treat angle brackets as placeholders.
Use the authorized Linear connection (native integration or MCP). If unavailable, stop before making changes and explain what access is missing.

Use the absolute docs parent supplied by the user, then the configured docs parent ("${user_config.projects_dir}", ignore if empty or unresolved), then the APB_PROJECTS_DIR environment variable. If none is available, ask for the absolute path. Use it as `<docs-root>`. Keep project names to one directory component and reject traversal outside this folder.

## Inputs

- `<project>` — project name (e.g., `ClinGuide`, `DeviceDashboard`). Used as folder name and repo name.
- `<description>` — one-line description of the project. If not provided, ask the user.

## Step 1 — Create project docs folder and files

Create the folder at:
```
<docs-root>/<project>/
```

Create the following files. **Every file should have headers only with no pre-filled content** — the user fills these in during Stage 1 thinking. Do not generate placeholder content, sample text, or examples inside the sections.

### File 1: `<project> - Project Brief.md`
```markdown
# <project> — Project Brief

## Problem Statement


## Target User


## Scope Boundaries


## Success Criteria

```

### File 2: `<project> - Architecture.md`
```markdown
# <project> — Architecture

## System Overview


## Components


## Data Flow


## External Dependencies


## Open Design Questions

```

### File 3: `<project> - Open Questions.md`
```markdown
# <project> — Open Questions

> Running list of unknowns. Add questions as they come up. Move to decisions.md when resolved.

| # | Question | Status | Resolved Date | Decision Link |
|---|----------|--------|---------------|---------------|

```

### File 4: `<project> - Development Roadmap.md`
```markdown
# <project> — Development Roadmap

## Milestones

> Milestones, not tickets. "V1 ships with intake + search + ranking" is a milestone. Tickets live in Linear.

### Phase 1:


### Phase 2:


### Phase 3:


## Definition of Done

```

### File 5: `decisions.md`
```markdown
# <project> — Decision Log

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

Bind the supplied project name and description as shell variables `project` and `description` using safe quoting. Check for an existing repo. Stop on authentication or network errors.
```
gh repo view "$project"
```

- If it exists, print "GitHub repo already exists" and skip creation.
- If it does not exist, create it:
```
gh repo create "$project" --private --description "$description" --clone
```

If creating a new repo, initialize it with a README stub, `.gitignore` (Python or Node depending on project context — ask if unclear), and no license.

## Step 3 — Create Linear project

Use the connected Linear integration to:

1. **Get the user's teams** — list teams and use the first one (or ask if multiple exist)
2. **Create a project** with:
   - Name: `<project>`
   - Description: `<description>`
3. **Create a first cycle** (if the team uses cycles)
4. **Create one placeholder issue** in the project:
   - Title: "Define Phase 1 acceptance criteria"
   - Description: "Break down the first roadmap milestone into Linear issues with acceptance criteria. Each issue should be finishable by someone who hasn't seen the codebase."
   - Priority: High

## Step 4 — Print summary

Print a checklist showing what was created and what the user still needs to do manually:

```
Project "<project>" scaffolded:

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

Show the following skills using the current harness’s invocation syntax, or describe each by name if it has no command menu.

- Begin a Linear issue with `start <issue-id>`, then code and commit as usual.
- Optionally use `draft` to capture a decision or `sync` to update Linear.
- Run `ship` for verification, review, push, PR creation and Linear sync. Use `open-pr` for PR creation alone.
- After merge, run `close` to record the outcome. Use `audit <project>` to revisit decisions later.

## Rules

- Do NOT generate sample content, placeholder text, or examples inside the docs files. Headers only. The user does the thinking.
- Do NOT create Linear issues beyond the single placeholder. Issue creation is Stage 2 planning work — the user does that deliberately.
- If any step fails, continue with the others and report what failed at the end.
- If the project docs folder already exists, warn the user and ask before overwriting.
