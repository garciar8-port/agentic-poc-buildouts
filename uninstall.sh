#!/usr/bin/env bash
#
# uninstall.sh — remove the skills installed by install.sh (manual install only).
# If you installed as a plugin, use:  claude plugin uninstall apb@agentic-poc-buildouts
# Leaves any .bak.* backups in place. Does not touch your docs folder.
#
set -euo pipefail

SKILLS_DIR="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
SKILLS=(kickoff start draft sync ship open-pr close audit)

echo "This will remove these skills from $SKILLS_DIR:"
printf '  /%s\n' "${SKILLS[@]}"
read -r -p "Proceed? [y/N]: " ok
[[ "${ok:-N}" =~ ^[Yy]$ ]] || { echo "Aborted."; exit 0; }

for s in "${SKILLS[@]}"; do
  if [[ -d "$SKILLS_DIR/$s" ]]; then
    rm -rf "${SKILLS_DIR:?}/$s"
    echo "  removed /$s"
  fi
done
echo "Done. Any $SKILLS_DIR/*.bak.* backups were left untouched."
