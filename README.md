# Agentic Proof-of-Concept Buildouts

A skill-driven development workflow for [Claude Code](https://code.claude.com). Eight slash commands put hard edges on the **seams** of an agent-built project (starting it, starting an issue, shipping, closing out, auditing) while leaving the coding in between as plain prompting.

The skills wire three systems together:

- **Docs folder** (an Obsidian vault or any local markdown directory): where you *think*. Brief, architecture, open questions, roadmap, decision log.
- **Linear**: where you *plan*. Issues with acceptance criteria, status.
- **GitHub**: where you *execute*. Branches, commits, PRs.

The skills don't write the code. They fire when you cross a boundary, so the mechanical bookkeeping (branch names, PR bodies, Linear status, decision capture) is deterministic and never skipped. The full four-stage model is in [`docs/workflow.md`](docs/workflow.md).

## Install

**As a plugin (recommended).** Inside Claude Code:

```
/plugin marketplace add garciar8-port/agentic-poc-buildouts
/plugin install apb@agentic-poc-buildouts
```

Or from a shell:

```bash
claude plugin install apb --marketplace garciar8-port/agentic-poc-buildouts
```

The plugin has one required setting, **Project docs folder**: the absolute path where each project gets its docs subfolder (for example your Obsidian vault's projects folder). It's the only machine-specific value. Set it right after installing:

```
/plugin configure apb@agentic-poc-buildouts
```

or in one step from a shell:

```bash
claude plugin install apb@agentic-poc-buildouts --config projects_dir="/absolute/path/to/your/projects"
```

The plugin also declares the Linear MCP server (`https://mcp.linear.app/mcp`); the first Linear call will prompt you to sign in. Update later with `claude plugin update apb@agentic-poc-buildouts`.

**Try it without installing:**

```bash
git clone https://github.com/garciar8-port/agentic-poc-buildouts
claude --plugin-dir ./agentic-poc-buildouts
```

**Manual install** (bare `/kickoff` etc. copied into `~/.claude/skills`, no plugin namespace, no auto-update):

```bash
git clone https://github.com/garciar8-port/agentic-poc-buildouts
cd agentic-poc-buildouts && ./install.sh
```

Skills are invoked by bare name (`/kickoff`) when nothing else on your harness has that name, and as `/apb:kickoff` otherwise.

## Which skill, when

```
  STEP                     WHAT YOU'RE DOING                              USE
  ───────────────────────────────────────────────────────────────────────────────────
  Start a project          scaffold docs / Linear / GitHub                /kickoff
  Begin an issue           pull Linear issue, branch, mark In Progress    /start <id>
  Write code / iterate     prompt the agent, make changes                 just Claude — no skill
  Commit as you go         save logical chunks                            just git  (optional: /sync)
  Mid-session checkpoint   pre-draft the decision entry + outcome note    /draft
  "I'm done"               verify, simplify, push, open PR, In Review     /ship
  End the session          write decision log, close the issue            /close
  After it ships           drill yourself on the decisions                /audit
```

Minimal habit: the two boundaries worth never skipping are the **exit**. `/ship` instead of pushing by hand, then `/close` to capture the decision log. Everything in between, keep prompting Claude as normal.

## The eight skills

| Skill | What it does |
|---|---|
| `/kickoff <name> "<desc>"` | Scaffolds a new project: docs subfolder with five header-only files (Project Brief, Architecture, Open Questions, Development Roadmap, `decisions.md`), a GitHub repo, a Linear project with a first placeholder issue. Prints the skill map. |
| `/start [id]` | Pulls a Linear issue (offers a pick list if no ID), refuses on a dirty tree, branches off fresh `main` as `<id>-<slug>`, writes a session `.scratchpad.md`, marks the issue In Progress. |
| `/draft [id]` | Mid-session bridge. Reads the scratchpad and git activity, drafts a Linear outcome note and an ADR entry, shows both for approval, then writes them. Optional; `/close` works without it. |
| `/sync [id]` | Bookkeeping only. Reflects branch/PR state into Linear (status plus a brief comment). Four cases: merged, PR open, commits but no PR, nothing yet. Forward-only and idempotent. |
| `/ship [id]` | The exit gate. Verify (a `/verify` skill if present, otherwise the repo's own test/lint/build) → `/simplify` → clean-tree check → push → `/open-pr` → `/sync` to In Review. Verification failure is blocking. |
| `/open-pr [id]` | Single-purpose: opens a GitHub PR whose body has Summary, Linear Issue, Acceptance Criteria, and Test Plan sections. |
| `/close [id]` | End-of-session capture. Appends a four-field ADR entry to the project's `decisions.md`, closes the Linear issue with an outcome note, surfaces the next issue. |
| `/audit <name>` | Post-ship Socratic review. Picks 8 to 10 logged decisions, quizzes you on trade-offs, classifies each Solid / Shaky / Study target, writes `audit-YYYY-MM-DD.md` with a confidence score. |

`/simplify` (called by `/ship`) is a **built-in Claude Code skill**; it is not part of this repo.

## Prerequisites

- **Claude Code** 2.1 or later.
- **git** and the **GitHub CLI** (`gh`), authenticated: `gh auth login`.
- A **Linear** workspace. The plugin declares Linear's hosted MCP server; manual installers add it with `claude mcp add --transport http linear https://mcp.linear.app/mcp`.
- A **local docs folder** where each project gets a subfolder.

## Conventions worth knowing

- **One issue at a time.** `/start` refuses to run on a dirty tree; `/ship` won't push if verification fails. These hard stops are the point.
- **Branch = `<issue-id>-<slug>`.** Every skill parses the Linear ID back out of the branch name, so most commands take no argument once you've `/start`ed.
- **`decisions.md` is append-only.** `/draft`, `/close`, and `/audit` read it; the compounding value is in never overwriting it.
- **Status only moves forward.** `/sync` won't walk a Linear issue backward.
- **Drafts are drafts.** `/draft` and `/close` show you the ADR entry before writing it. Nothing lands in your docs or Linear without approval.

## Repo layout

```
.claude-plugin/
  plugin.json          plugin manifest (name, version, the projects_dir setting)
  marketplace.json     lets this repo serve as its own marketplace
.mcp.json              declares the Linear MCP server
skills/<name>/SKILL.md the eight skills
docs/workflow.md       the four-stage model the skills implement
install.sh             manual install (copies skills, bakes in the docs path)
uninstall.sh           reverses install.sh
```

## Customizing

The skills are plain Markdown. To change the workflow (different Linear statuses, a different ADR shape, extra scaffold files), fork the repo, edit `skills/*/SKILL.md`, and point your marketplace at the fork. If you swap Linear for another tracker or the docs folder for Notion, you'll be rewriting the MCP calls and doc-writing steps inside each skill; this kit keeps the stack fixed on purpose.

## License

MIT.
