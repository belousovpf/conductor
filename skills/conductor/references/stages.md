# Stages

One entry per stage: **needs** (approved handoffs that must exist), **adapter** (the default from `config.yaml`; how to run it is in [`adapters.md`](adapters.md)), **writes** (the handoff and the sections it must contain). Every handoff starts from [`../templates/handoff.md`](../templates/handoff.md); `inputs` lists the files it was built from.

When a precondition names a stage the mode skips, the nearest earlier approved handoff stands in (e.g. Quick mode's build reads the shape notes in `STATE.md`).

## 0. discover — `00-discover/OPPORTUNITY.md`

- **Needs:** nothing. Product mode only, or on request.
- **Adapter:** default `crewai:discover_crew`, falling back to Conductor-native when the crew can't run. Conductor-native: pull signals with `last30days:last30days` (social / community chatter), `product-management:competitive-brief` (competitors), `product-management:synthesize-research` (interviews, notes, feedback), plus `10-learn/LEARNINGS.md` from the previous cycle if one exists. Or `crewai:discover_crew`: a CrewAI research crew that drafts the whole brief (see `adapters.md`); then add what only the native helpers reach (the user's notes, previous LEARNINGS) to its draft.
- **Writes:** problem, who has it, evidence (with sources), alternatives people use today, why now, size of the opportunity, a go / no-go recommendation for building.

## 1. brainstorm — `01-idea/IDEA.md`

- **Needs:** `OPPORTUNITY.md` in Product mode; nothing in Feature mode.
- **Adapter:** `superpowers:brainstorming`. It explores context and proposes 2–3 approaches before converging.
- **Writes:** the idea in one paragraph, the 2–3 approaches considered with trade-offs, the chosen approach and why, open questions for shaping. Link Superpowers' own design doc if it wrote one.

## 2. shape — `02-shape/BRIEF.md`, `02-shape/GLOSSARY.md`, `02-shape/decisions/ADR-NNN-*.md`

- **Needs:** `IDEA.md` (Feature / Product). Quick mode: no handoff needed; run shape **lite** in chat (a handful of questions) and record the answers as a short "Shape notes" section in `STATE.md`.
- **Adapter:** `grill-with-docs` inside a repo with docs worth keeping; `grill-me` otherwise.
- **Writes:** the brief (problem, users, scope, non-scope, constraints, decisions with reasons, risks); glossary of the domain terms the interview settled; one ADR per hard-to-reverse decision. Done when every branch of the interview's decision tree is closed or listed as an explicit open question.

## 3. spec — `03-spec/SPEC.md`

- **Needs:** `BRIEF.md`.
- **Adapter:** `to-spec` (engineering spec); `product-management:write-spec` or `prd` when the user wants a PM-style PRD.
- **Writes:** goals, non-goals, user stories, acceptance criteria per story (testable), data / API changes, edge cases, out-of-scope. Every story gets an ID (`S1`, `S2`…) that later stages reference.

## 4. ui — `04-ui/UI-PROPOSAL.md` (+ `04-ui/options/`)

- **Needs:** `SPEC.md` (Quick: shape notes). Skip with a log line when the work has no UI.
- **Adapter:** `ui-proposals` for the options; then refine with `frontend-design:frontend-design`; self-review with `design:design-critique` and `design:accessibility-review`; `design:design-handoff` for the component spec.
- **Steps:**
  1. Map every screen and its states (empty, loading, error, success) from the stories.
  2. Propose 2–3 directions that differ in layout and flow (Quick: one), each with a one-line rationale and trade-off, on one page with a preview link. Put the link in `STATE.md` (`preview_url`).
  3. **Mid-stage gate:** the user picks one, mixes parts, or sends it back.
  4. Refine the chosen one to high fidelity, publishing a new version at the same link so the URL never changes.
  5. Run the critique and WCAG AA check; fix what they find.
- **Writes:** `preview_url` in front matter; chosen direction and why; screens mapped to story IDs; component spec (states, tokens, breakpoints); critique / a11y findings and fixes.

## 5. plan — `05-plan/ROADMAP.md`, `05-plan/plans/*.md`

- **Needs:** `SPEC.md`, and `UI-PROPOSAL.md` unless ui was skipped.
- **Adapter:** Feature → `superpowers:writing-plans`. Product → `gsd:new-project` then `gsd:plan-phase` per phase.
- **Writes:** `ROADMAP.md` (milestones → phases, or a single phase for a feature) and one plan per phase with bite-sized, testable tasks, each naming the story IDs and screens it serves. Done when every story ID appears in at least one task.

## 6. backlog — `06-backlog/BACKLOG.md`

- **Needs:** approved plan.
- **Adapter:** `to-tickets`, writing locally. When `config.yaml` has `tracker: jira`, mirror with the `jira-issue` skill and record the keys.
- **Writes:** epic → stories → tasks, each with its blocking edges, story IDs and plan task; tracker keys when mirrored.

## 7. build — `07-build/log/<task-id>.md`

- **Needs:** approved plan (and backlog in Feature / Product). Quick: shape notes.
- **Adapter:** Feature → `superpowers:subagent-driven-development` (one fresh sub-agent per task, `superpowers:test-driven-development` inside). Product → `gsd:execute-phase` as the runner, each task run with TDD. Quick → `gsd:quick`, or `superpowers:test-driven-development` directly; `superpowers:systematic-debugging` for a bug.
- **Writes:** one log per task: what changed, tests added (red → green), commits, deviations from the plan. Done when every planned task has a log and the test suite is green.

## 8. verify — `08-verify/VERIFICATION.md`

- **Needs:** every build task logged.
- **Adapter:** three checks — `superpowers:requesting-code-review` (code quality), `code-review` against `SPEC.md` (spec compliance), `gsd:verify-work` (manual UAT against the screens at `preview_url`). Close with `superpowers:verification-before-completion`.
- **Writes:** findings from each check with severity, what was fixed, UAT results per story ID, evidence (test output, screenshots). Done when every acceptance criterion is marked pass / fail with evidence.

## 9. ship — `09-release/RELEASE.md`

- **Needs:** `VERIFICATION.md` with no open blocking finding.
- **Adapter:** `superpowers:finishing-a-development-branch` for the PR; release notes and checklist are Conductor-native. Stack-neutral: CI / deploy steps are run by the user unless an adapter for them is added.
- **Writes:** changelog, link to the PR, go / no-go checklist (tests, migrations, flags, rollback plan, monitoring), the decision and its date. Pushing, opening a PR or deploying each needs the user's yes.

## 10. learn — `10-learn/LEARNINGS.md`

- **Needs:** a release that has been live long enough to have signal.
- **Adapter:** Conductor-native with `product-management:metrics-review` and `product-management:synthesize-research`.
- **Writes:** what users did (metrics vs. goals in `SPEC.md`), what they said, what surprised us, and seeds for the next Discover. A new cycle starts from here.
