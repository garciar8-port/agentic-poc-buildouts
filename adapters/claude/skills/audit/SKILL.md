---
name: audit
description: "Post-ship decision audit. Reads decisions.md, selects 8-10 decisions, quizzes you on trade-offs, and identifies study targets. Use after shipping a project."
disable-model-invocation: true
---

# Audit

Structured review of architectural and implementation decisions after a project ships. Turns "shipped a project" into "own a project."

Run only on explicit request or as an explicit step of another requested skill. Read inputs from the request or invocation arguments. Treat angle brackets as placeholders.

Use the absolute docs parent supplied by the user, then the configured docs parent ("${user_config.projects_dir}", ignore if empty or unresolved), then the APB_PROJECTS_DIR environment variable. If none is available, ask for the absolute path. Use it as `<docs-root>`. Keep project names to one directory component and reject traversal outside this folder.

## Inputs

- `<project>` — project name, matching the project docs folder name (e.g., `MyProject`). Required.

## Step 1 — Load the decision log

Read the file at:
```
<docs-root>/<project>/decisions.md
```

If the file doesn't exist, stop and tell the user:
```
No decisions.md found for "<project>". Check the project name or path.
```

Parse all ADR entries. Each entry starts with `## [Decision title] — YYYY-MM-DD` and has four fields: Context, Decision, Alternatives, Consequences.

Count the total number of entries.

## Step 2 — Select decisions to audit

If there are no entries, explain that a decision log is needed and stop. If there are 10 or fewer entries, audit all of them.

If there are more than 10, select 8-10 using these priorities:
1. Decisions that mention architectural choices (database, framework, deployment, API design)
2. Decisions that list multiple alternatives (richer trade-off surface)
3. The most recent decisions (freshest, most relevant)
4. Any decision where the Consequences field mentions risk, cost, or tech debt

Tell the user which decisions were selected and why any were skipped.

## Step 3 — Walk through each decision

Present **one decision at a time**. For each:

1. Show the full ADR entry
2. Ask two questions:
   - "Can you defend this? What was the alternative, and why does your choice beat it?"
   - "When would you have picked the alternative instead?"
3. Wait for the user's response
4. Based on their response, classify the decision:
   - **Solid** — user can articulate the trade-off clearly and explain when the alternative wins
   - **Shaky** — user remembers the decision but struggles with the trade-off reasoning
   - **Study target** — user cannot defend it or doesn't remember why they made the choice

**Do not explain the trade-offs yourself.** Do not suggest answers. Do not teach. The entire point is that the user articulates it. If they can't, that's the valuable signal.

After classifying, briefly acknowledge and move to the next decision. Do not linger.

## Step 4 — Produce audit summary

After all decisions are reviewed, write a summary file at:
```
<docs-root>/<project>audit-YYYY-MM-DD.md
```

Format:

```markdown
# <project> — Audit Summary (YYYY-MM-DD)

## Results

**Reviewed:** X decisions
**Solid:** Y | **Shaky:** Z | **Study targets:** W

## Solid decisions (no action needed)
- [Decision title] — YYYY-MM-DD

## Shaky (review when relevant)
- [Decision title] — YYYY-MM-DD: [one-line note on what was unclear]

## Study targets (dig into these)
- [Decision title] — YYYY-MM-DD: [what to study — e.g., "compare exponential vs linear backoff under high concurrency"]

## Confidence score
Y / X reviewed = XX%
```

## Step 5 — Print closing summary

```
Audit complete for <project>.

Solid: Y | Shaky: Z | Study targets: W
Confidence: XX%

Study targets saved to: .../audit-YYYY-MM-DD.md

Focus your next learning block on the study targets — those are where your understanding is thinnest.
```

## Rules

- This is a **Socratic exercise**. Never provide the "right" answer. Never explain trade-offs on behalf of the user. If they struggle, that's the output — classify it as a study target and move on.
- Present one decision at a time. Do not dump the full list.
- The audit summary should be scannable in under 5 minutes. It's a punch list, not a report.
- The study target notes should be specific enough to act on — "study databases" is useless; "compare connection pooling strategies for serverless deployments" is actionable.
- Use today's date for the audit file name and header.
