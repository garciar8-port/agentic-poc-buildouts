# The Workflow

A four-stage loop for shipping proofs of concept with an AI coding agent while keeping durable understanding of what you built and why. The skills in this repo fire at the boundaries between stages; the coding in between is ordinary prompting.

---

## The loop

```
1. Thinking   →   2. Planning   →   3. Execution   →   4. Capture   →  (back to 1)
   docs folder      Linear           your agent          GitHub +
   + agent                           + your editor       Linear +
                                                         docs folder

   kickoff          start            (just prompt)       draft  ship
                                     sync (optional)     open-pr  close
                                                         then: audit
```

Each stage has its own surface, its own artifacts, and its own mode of thinking. The stages run in order inside a cycle, but the loop is continuous: the capture stage feeds the next thinking stage, and that handoff is where most of the compounding value lives.

---

## Stage 1 — Thinking (docs folder + agent)

**Purpose:** define the problem. Not how to solve it. What it is and why it matters.

**Mode:** divergent. Write sloppy. Iterate.

**Artifacts** (all scaffolded, headers only, by `kickoff`):

- **Project Brief.** One page. Problem statement, target user, scope boundaries, success criteria. If you can't state the problem in three sentences, you're not ready to plan.
- **Architecture.** Rough. Boxes, arrows, component names. Allowed to be wrong. The point is to externalize the model so you can critique it.
- **Open Questions.** Running list of things you don't have answers to yet. A parking lot so unknowns don't block progress and don't get lost.
- **Development Roadmap.** Milestones, not tickets. "V1 ships with intake + search + ranking" is a milestone. "Implement retry with backoff" is a ticket. Milestones live here; tickets live in Linear.
- **decisions.md.** Created empty. Append-only from here on.

**Discipline:** if you find yourself writing implementation details in the brief, stop. You've jumped ahead to Stage 3 in your head. Come back up.

---

## Stage 2 — Planning (Linear)

**Purpose:** turn the roadmap into finishable units of work.

**Mode:** convergent. Be specific. Define *done* before you start.

**Artifacts:**

- **A Linear project** per build (one project per repo, typically). `kickoff` creates it with a single placeholder issue: "Define Phase 1 acceptance criteria."
- **Issues with acceptance criteria.** The criteria are the whole point. "Implement retry logic" is not planned. "Add retry with exponential backoff and jitter to the API client, covering 429 and 5xx, with unit tests for retry count and backoff" is planned.
- **Priority and milestone tags** so the backlog stays legible as it grows.
- **A cycle or sprint boundary.** Even solo, the time box prevents drift.

**Discipline:** the test of a good issue is that someone who hasn't seen the codebase could pick it up and finish it without asking you questions. If your issues fail that test, you'll drift during execution.

---

## Stage 3 — Execution (your agent + your editor)

**Purpose:** write the code. Just that.

**Mode:** focused. One issue at a time.

**Artifacts:**

- **Branch per issue**, named `<issue-id>-<slug>`. `start` creates it from a fresh `main` and refuses to run on a dirty tree.
- **Small commits, tests alongside.** Tests are not a separate phase; they land with the code.
- **Session scratchpad.** `start` writes `.scratchpad.md` in the repo root with the acceptance criteria and three sections: what I tried, what worked, what didn't. It feeds Stage 4.

**Discipline:** resist documenting heavily during execution. Writing docs while writing code means doing both poorly. Capture the *what* (commits) and the *what I tried* (scratchpad) here. Save the *why* for Stage 4.

`sync` is optional bookkeeping during this stage: it reflects branch and PR state into the Linear issue, forward-only and idempotent.

---

## Stage 4 — Capture (GitHub + Linear + docs folder)

**Purpose:** close the loop. This is the stage most people skip and the one that compounds most.

**Mode:** reflective. Deliberate. Non-negotiable.

**Three-system split:**

- **GitHub: what changed.** A PR with a useful body, merged commits, readable history. Code-level truth. `ship` reviews the diff and verifies the final commit, pushes, and calls `open-pr`. Verification failure blocks the push.
- **Linear: what's done and what's next.** Issue closed with a brief outcome note, next-up surfaced, blockers visible. Project-level truth. `ship` moves the issue to In Review; `close` moves it to Done.
- **Docs folder: why.** The `decisions.md` entry. Reasoning-level truth. `draft` can save an approved entry mid-session. After merge, `close` checks for an existing entry before adding one.

**The ADR-style decision entry (four fields, no more):**

```
## [Decision title] — YYYY-MM-DD

Context: what prompted the decision
Decision: what I did
Alternatives: what else I considered
Consequences: what this costs or enables
```

One per session per non-trivial decision. Over a project it becomes the decision log. Over a year it becomes the most valuable document you own, and the one that makes the audit step easy instead of grueling.

**Discipline:** capture happens at the end of every session, not "when there's time." `close` exists so it is one command, not a chore.

---

## The audit step

After a project ships and before the next one starts, spend roughly 20 to 30 percent of the build time on an audit. `audit <project>` runs it.

Not re-reading every line of code. Not trying to understand everything.

Instead: pick 8 to 10 specific decisions from `decisions.md`. For each, verify you can defend it cold. What was the alternative? Why does your choice beat it? When would you have picked the alternative instead? Each decision lands in one of three buckets:

- **Solid.** You can defend it. No action.
- **Shaky.** You can partly defend it. Review when relevant.
- **Study target.** You can't defend it. That's the next thing to learn.

`audit` writes the result as `audit-YYYY-MM-DD.md` next to the decision log, with a confidence score.

This is what turns "shipped a project" into "own a project." An agent lets you ship faster than you can learn in real time. The audit is what makes the learning catch up.

---

## Why this works

The workflow is structurally identical to how senior engineering teams operate:

- Docs folder ≈ internal design docs
- Linear ≈ team backlog
- your agent + editor ≈ individual engineers executing tickets
- Commits + Linear updates + decision log ≈ team documentation and retros

Running this solo means you're already running the loop that scales to a team. When the proof of concept needs to staff up, you bring the workflow with you instead of inventing it under pressure.

---

## Kickoff checklist for a new project

`kickoff` does the mechanical items. The thinking items are yours.

- [ ] Docs: project brief written (problem, user, scope, success)
- [ ] Docs: architecture sketch drafted (allowed to be rough)
- [ ] Docs: open questions log started
- [ ] Docs: roadmap of milestones
- [ ] Docs: `decisions.md` created (empty, ready)
- [ ] Linear: project created, tied to repo
- [ ] Linear: first cycle's issues written with acceptance criteria
- [ ] GitHub: repo initialized, README stub, `.gitignore`, license
- [ ] Calendar: audit session blocked for roughly three weeks out

Once all of these are checked, run `start` on the first issue. Not before.
