#!/usr/bin/env bash
#
# install.sh — manual install of the Agentic Proof-of-Concept Buildouts skills.
#
# Prefer the plugin install (see README): /plugin marketplace add garciar8-port/agentic-poc-buildouts
# Use this script only if you want the skills copied straight into ~/.claude/skills
# (bare /kickoff etc. with no plugin namespace, no auto-update).
#
# It copies the eight skills and fills in the one machine-specific value: where your
# per-project docs folder lives (the value the plugin would otherwise take from its
# `projects_dir` setting).
#
# Usage:
#   ./install.sh                      # interactive; installs to ~/.claude/skills
#   ./install.sh --projects-dir DIR   # non-interactive docs folder
#   ./install.sh --skills-dir DIR     # install somewhere other than ~/.claude/skills
#   CLAUDE_SKILLS_DIR=... ./install.sh # same, via env
#
set -euo pipefail

KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC_DIR="$KIT_DIR/skills"
SKILLS=(kickoff start draft sync ship open-pr close audit)

SKILLS_DIR="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
PROJECTS_DIR=""

# ---- args ----
while [[ $# -gt 0 ]]; do
  case "$1" in
    --projects-dir) PROJECTS_DIR="${2:-}"; shift 2 ;;
    --skills-dir)   SKILLS_DIR="${2:-}";   shift 2 ;;
    -h|--help)
      grep '^#' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; exit 1 ;;
  esac
done

echo "Agentic Proof-of-Concept Buildouts — manual installer"
echo "====================================================="
echo

# ---- 1. Prerequisite checks (warn, don't block) ----
missing=()
command -v git >/dev/null 2>&1 || missing+=("git")
command -v gh  >/dev/null 2>&1 || missing+=("gh (GitHub CLI)")
if [[ ${#missing[@]} -gt 0 ]]; then
  echo "⚠  Missing tools these skills rely on: ${missing[*]}"
  echo "   Install them before using /kickoff, /ship, /open-pr, /sync."
  echo
fi
echo "ℹ  Also required (can't be auto-checked here):"
echo "   - A Linear MCP server connected in Claude Code   (used by kickoff/start/draft/sync/ship/close)"
echo "     e.g.  claude mcp add --transport http linear https://mcp.linear.app/mcp"
echo "   - gh authenticated:  gh auth login"
echo "   - The built-in /simplify skill (ship uses it). /verify is optional; ship falls back to the repo's own checks."
echo

# ---- 2. Resolve the projects/docs directory ----
expand_path() {  # expand leading ~ and strip a trailing slash
  local p="$1"
  [[ "$p" == "~"* ]] && p="${p/#\~/$HOME}"
  p="${p%/}"
  printf '%s' "$p"
}

if [[ -z "$PROJECTS_DIR" ]]; then
  default="$HOME/projects"
  for cand in "$HOME/Desktop/Obsidian Vault/Personal Projects" "$HOME/Documents/Obsidian Vault/Projects" "$HOME/notes/projects"; do
    [[ -d "$cand" ]] && { default="$cand"; break; }
  done
  echo "Where do your per-project docs live? Each project gets a subfolder here"
  echo "containing its Project Brief, Architecture, decisions.md, etc. (Your Obsidian"
  echo "vault's projects folder, or any local markdown directory.)"
  read -r -p "Projects docs folder [$default]: " answer
  PROJECTS_DIR="${answer:-$default}"
fi
PROJECTS_DIR="$(expand_path "$PROJECTS_DIR")"

if [[ ! -d "$PROJECTS_DIR" ]]; then
  read -r -p "Folder '$PROJECTS_DIR' does not exist. Create it? [Y/n]: " mk
  if [[ "${mk:-Y}" =~ ^[Yy]?$ ]]; then
    mkdir -p "$PROJECTS_DIR"
    echo "  created $PROJECTS_DIR"
  else
    echo "  continuing without creating it — skills will write there at runtime."
  fi
fi
echo
echo "Projects docs folder: $PROJECTS_DIR"
echo "Installing skills to:  $SKILLS_DIR"
echo

# ---- 3. Install each skill ----
mkdir -p "$SKILLS_DIR"
stamp="$(date +%Y%m%d-%H%M%S)"
for s in "${SKILLS[@]}"; do
  dest="$SKILLS_DIR/$s"
  if [[ -e "$dest" ]]; then
    mv "$dest" "$dest.bak.$stamp"
    echo "  backed up existing '$s' -> $s.bak.$stamp"
  fi
  mkdir -p "$dest"
  cp "$SRC_DIR/$s/SKILL.md" "$dest/SKILL.md"
  # Fill the plugin config token with the real path. perl + env var avoids sed
  # delimiter/escaping issues with paths containing spaces or slashes.
  PROJECTS_DIR="$PROJECTS_DIR" perl -pi -e 's/\$\{user_config\.projects_dir\}/$ENV{PROJECTS_DIR}/g' "$dest/SKILL.md"
  echo "  installed /$s"
done

# ---- 4. Verify no token survived ----
if grep -l 'user_config\.projects_dir' "$SKILLS_DIR"/{kickoff,draft,close,audit}/SKILL.md >/dev/null 2>&1; then
  echo
  echo "⚠  A \${user_config.projects_dir} token was left unfilled — check the files above." >&2
  exit 1
fi

cat <<EOF

✓ Installed ${#SKILLS[@]} skills into $SKILLS_DIR

Try it:
  /kickoff MyProject "one-line description"     scaffold a new project
  /start   ABC-42                               begin a Linear issue
  /ship    ABC-42                               verify → simplify → push → PR → Linear In Review
  /close   ABC-42                               capture decisions, close the issue
  /audit   MyProject                            Socratic review after it ships

The full workflow model is in docs/workflow.md; the "which skill, when" map is in README.md.
To remove everything later: ./uninstall.sh
EOF
