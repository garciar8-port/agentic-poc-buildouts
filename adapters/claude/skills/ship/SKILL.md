---
name: ship
description: "Review and verify a committed change, push the branch, open a GitHub PR and sync Linear. Use when the user explicitly requests shipping for review."
disable-model-invocation: true
---

# Ship

Run only on explicit request. Read the optional Linear issue ID from the request or invocation arguments. Otherwise infer it from the branch (for example, `cre-42-add-retries` maps to `CRE-42`). Ask if unclear.

## 1. Check prerequisites

- Confirm a feature branch, GitHub CLI access and an authorized Linear integration (native or MCP).
- Locate the [open-pr](../open-pr/SKILL.md) and [sync](../sync/SKILL.md) instructions beside this skill. Read them directly if the harness cannot invoke skills by name. Stop before pushing if either is unavailable.
- Inspect `git status --short`. If there are changes, show them and ask which files to commit and what message to use. Stage only approved files. Keep session notes local unless explicitly requested. Stop if unresolved changes remain.

## 2. Review the change

Review `git diff main...HEAD` for defects, unnecessary complexity, duplication and missed reuse. Use a review tool if available or inspect the diff directly. Present concrete findings and ask whether to fix or defer them. Require explicit acknowledgement before deferring. If fixes are made, return to step 1.

## 3. Verify the final commit

Record `git rev-parse HEAD`. Run the project's verification workflow or discover its test, lint, typecheck and build commands from repository instructions and manifests. If no checks exist, agree on a manual check with the user and perform it.

If a check fails or cannot run, report the blocker and stop before pushing, creating a PR or updating Linear. Recheck HEAD and `git status --porcelain` immediately before pushing. If the commit or working tree changed, restart at step 1.

## 4. Publish and sync

1. Follow the **open-pr** skill with the resolved issue ID. It handles the push and creates or finds the PR. Stop on errors or a closed or merged PR.
2. Follow the **sync** skill with the same ID to reflect the PR in Linear. If syncing fails, report the PR URL and the remaining work. Retry sync without creating another PR.
3. Report the verified commit, checks, deferred findings, PR URL and observed Linear status. Recommend **close** after merge. Leave the decision log and issue closure to that step.
