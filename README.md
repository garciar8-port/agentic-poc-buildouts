# Agentic Proof-of-Concept Buildouts

A skill-driven development workflow for agentic builds. Eight portable [Agent Skills](https://agentskills.io/specification) connect Linear issues, GitHub pull requests, and a Markdown log of **why you made each decision**.

Use `start` to create a branch, work with your agent as usual, then use `ship` to open a pull request. After merge, `close` records the trade-offs. Later, `audit` quizzes you on those decisions.

## Choose your harness

The [shared skills](skills) are plain Markdown. Each one describes its inputs, steps, and expected results. Use your harness’s skill picker or ask the agent to read a file directly.

| Harness | Setup | Example request |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `./install.sh --target codex` | `$start CRE-42` |
| [Claude Code](https://code.claude.com/docs/en/plugins) | [Install the plugin](#claude-code-plugin) or run `./install.sh --target claude` | `/apb:start CRE-42` with the plugin, `/start CRE-42` with the script |
| Other Agent Skills clients | `./install.sh --skills-dir /absolute/path/to/skills` | Select `start` and provide `CRE-42` |
| Agents that can read local files | Keep the cloned folder accessible to your agent | “Read `skills/start/SKILL.md` from the kit and follow it for CRE-42 in my project.” |

For the full workflow, your agent needs file and shell access, Git, the [GitHub CLI](https://cli.github.com/) authenticated with `gh auth login`, and a Linear connection. Use your harness’s Linear integration or connect to [Linear’s MCP server](https://mcp.linear.app/mcp). To try just `audit`, all you need is access to the project’s Markdown notes.

### Local install

Clone the kit and run **one** setup command from the table. The installer uses Bash and Python 3.9+ with no third-party packages.

```bash
git clone https://github.com/garciar8-port/agentic-poc-buildouts.git
cd agentic-poc-buildouts
./install.sh --target codex
```

Codex installs go to `~/.agents/skills` and manual Claude installs go to `~/.claude/skills`. Override either with `--skills-dir`. Keep the eight folders together so `ship` can find `open-pr` and `sync`.

Set `APB_PROJECTS_DIR` in your agent’s environment, pass `--projects-dir "/absolute/path/to/projects"` when installing, or supply the folder when asked. For example, a docs parent of `/Users/alex/Projects` puts WeatherLog’s decision log at `/Users/alex/Projects/WeatherLog/decisions.md`.

To update, rerun the installer with the same options. To remove skills, run `./uninstall.sh` with the same target and skills directory. The scripts stop if they find modified or unmanaged skills. Move conflicting folders aside first, including copies from older installers.

### Claude Code plugin

Run these commands inside Claude Code. The plugin bundles Linear’s MCP configuration and uses **Project docs folder** for the docs parent.

```text
/plugin marketplace add garciar8-port/agentic-poc-buildouts
/plugin install apb@agentic-poc-buildouts
/plugin configure apb@agentic-poc-buildouts
```

For a single session, run `claude --plugin-dir ./adapters/claude` from the clone. To update an installed plugin, run `claude plugin update apb@agentic-poc-buildouts`.

## Walk through one issue

**Starting a new project?** Run `kickoff WeatherLog "Track daily rainfall by city"`. This creates a private GitHub repository if needed, a Linear project with a starter issue, and five Markdown files for the brief, architecture, open questions, roadmap, and decision log. Fill in the brief and define acceptance criteria in Linear before coding.

**Already have a project?** Open your agentic harness in your repository. The workflow assumes a clean working tree, a `main` branch, and an `origin` remote. To keep session notes local, add `.scratchpad.md` to your Git exclude file (`.git/info/exclude`) before starting. Replace `CRE-42` with your Linear issue ID.

1. **Start** with `start CRE-42`. The skill updates `main`, creates a branch such as `cre-42-add-rainfall-chart`, writes `.scratchpad.md`, and moves the issue to **In Progress**.
2. **Build and commit** as usual. Record what you tried in the scratchpad.
3. **Request review** with `ship`. The skill reviews the diff, verifies the final commit, pushes the branch, opens or finds the pull request, and moves the issue to **In Review**. Failed verification stops the push.
4. **After merge**, run `close CRE-42`. Review the context, decision, alternatives, and consequences. The skill appends the confirmed entry to `decisions.md`, posts the outcome in Linear, marks the issue **Done**, and suggests the next issue.

## Command reference

Omit `[id]` to pick an issue with `start` or let the other commands infer it from the branch name.

| Command | When to use it |
| --- | --- |
| [`kickoff <name> "<description>"`](skills/kickoff/SKILL.md) | Set up project notes, GitHub, and Linear. |
| [`start [id]`](skills/start/SKILL.md) | Begin an issue on a fresh branch. |
| [`draft [id]`](skills/draft/SKILL.md) | Review and save a decision and Linear outcome note while the work is fresh. |
| [`sync [id]`](skills/sync/SKILL.md) | Update Linear from the current branch and pull request without pushing code. |
| [`ship [id]`](skills/ship/SKILL.md) | Run the full review workflow, including `open-pr` and `sync`. |
| [`open-pr [id]`](skills/open-pr/SKILL.md) | Push and open a pull request independently of the verification steps in `ship`. |
| [`close [id]`](skills/close/SKILL.md) | Record the decision and close the Linear issue after merge. |
| [`audit <name>`](skills/audit/SKILL.md) | Revisit trade-offs from the decision log and save a dated report of topics to study. |

## Customize and test

Read the [four-stage workflow](docs/workflow.md) and edit the [shared skills](skills). The Claude package is generated from those files so the marketplace can install it directly. Rebuild it after editing and commit the generated changes alongside the source.

```bash
python3 adapters/manage.py build
python3 -m unittest discover -s tests
```

## License

[MIT](LICENSE)
