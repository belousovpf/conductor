---
name: conductor
description: Run a project through the Conductor lifecycle (discover → learn), handing each stage to the best part of GSD, Superpowers or Pocock's skills. Subcommands - discover [problem], quick, feature, product (start), status, approve, resume, mode, or a stage name.
disable-model-invocation: true
argument-hint: "[discover <problem> | quick | feature | product [idea] | status | approve | resume | mode <quick|feature|product> | <stage>]"
---

# Conductor

Conductor is the layer above GSD, Superpowers and Matt Pocock's skills. Each framework is strong at a different slice of the lifecycle and they collide when used together, so Conductor owns the **lifecycle and the state** and **delegates the craft**: for each stage it picks the one framework part that does that stage best, runs it, and makes it hand off through a single `.conductor/` folder.

You are the **conductor**: you keep the map, start each stage's adapter, write its handoff, and stop at the **gate**. The frameworks play the music.

## Rules that hold in every run

- **Gate.** Every stage ends with its handoff in `status: draft` and a question to the user. The user's own yes in chat (or `/conductor approve`) is the only thing that approves a gate; then, and only then, the next stage starts. A shorter artifact in Quick mode still gets its gate.
- **One source of truth.** The router decides what comes next from `.conductor/STATE.md` and the front matter of handoff files only. Frameworks may keep their native files (`.planning/`, `docs/superpowers/`); the stage's adapter always writes the Conductor handoff on top.
- **Stay in the stage.** Framework skills chain into their own next step (Superpowers brainstorming moves on to writing-plans, GSD discuss moves on to plan). When the current stage's handoff is written, stop the chain there and raise the gate; the next stage is Conductor's call.
- **Fold in auto-starts.** If a framework skill fires on its own mid-run (e.g. Superpowers brainstorming), check `STATE.md`: fold it into the current stage, or, if it is new work, offer to open a new run. Nothing runs twice.
- **Fresh context per unit of execution.** Build tasks run in fresh sub-agents (and worktrees for parallel work).
- **Modes only go up.** Quick → Feature → Product when hidden complexity shows up; never down.

## Stages and modes

| # | Stage | Folder / handoff | Quick | Feature | Product |
|---|---|---|---|---|---|
| 0 | discover | `00-discover/OPPORTUNITY.md` | | | ✓ |
| 1 | brainstorm | `01-idea/IDEA.md` | | ✓ | ✓ |
| 2 | shape | `02-shape/BRIEF.md` (+ `GLOSSARY.md`, `decisions/`) | lite, in chat | ✓ | ✓ |
| 3 | spec | `03-spec/SPEC.md` | | ✓ | ✓ |
| 4 | ui | `04-ui/UI-PROPOSAL.md` (+ `options/`) | 1 option, visible changes only | ✓ | ✓ |
| 5 | plan | `05-plan/ROADMAP.md`, `05-plan/plans/*.md` | | ✓ | ✓ |
| 6 | backlog | `06-backlog/BACKLOG.md` | | ✓ | ✓ |
| 7 | build | `07-build/log/*.md` | ✓ | ✓ | ✓ |
| 8 | verify | `08-verify/VERIFICATION.md` | ✓ | ✓ | ✓ |
| 9 | ship | `09-release/RELEASE.md` | ✓ | ✓ | ✓ |
| 10 | learn | `10-learn/LEARNINGS.md` | | | ✓ |

Pick the mode by work size: **quick** for a bug or small change under a day; **feature** for a feature in an existing product (days to two weeks); **product** for a new app or multi-milestone work. The `ui` stage is skipped automatically when the work has no UI (API, CLI, infra); record the skip in `STATE.md`.

Per-stage preconditions, adapter and handoff contents: [`references/stages.md`](references/stages.md). How to run each adapter (which are skills you can invoke, which you read and follow): [`references/adapters.md`](references/adapters.md). Read both before running any stage.

## Steps

Read `$ARGUMENTS` and take the matching branch by its first word; text after it (an idea or a problem) belongs to that branch.

### No argument: `/conductor`

1. Look for `.conductor/STATE.md` in the current project root.
2. **No state yet**: ask the user in one message what they want to build and propose a mode with a one-line reason. On their answer, create `.conductor/` from [`templates/STATE.md`](templates/STATE.md) and [`templates/config.yaml`](templates/config.yaml), set `project`, `goal`, `mode` and the first stage of that mode. `.conductor/` is committed with the project: it is the project's record. Then run that stage (step 4).
3. **State exists**: report in three lines: mode, current stage and its status, open blockers. If the current stage's handoff is `draft`, re-raise its gate. If it is `approved` or the stage is `pending`, go to step 4 for the next stage.
4. **Run a stage**: check its preconditions, run its adapter, write the handoff from [`templates/handoff.md`](templates/handoff.md), update `STATE.md` (`stage`, `stage_status: awaiting_approval`, log line), then end on the gate question: what was produced, where, and "Approve <stage> and move to <next stage>?". The stage is done when its handoff file exists with complete front matter and every section the stage requires in `stages.md` is filled.

### `quick` | `feature` | `product` (start shortcuts)

Start a new run in that mode without the mode question.

1. If `.conductor/STATE.md` already exists, report its mode and stage and ask whether the user meant `mode <x>` (upgrade) or a fresh run; stop until they answer.
2. Otherwise ask only "What do you want to build, and for whom?" (skip it if the rest of `$ARGUMENTS` already says, e.g. `/conductor feature CSV export for Car Check`).
3. Create `.conductor/` as in step 2 of the no-argument branch with the given mode, and run the mode's first stage (step 4).

### `status`

Print mode, current stage and status, gates passed (with dates), skipped stages, `preview_url` if set, open blockers, and the next stage. Change nothing.

### `approve`

1. Confirm a stage is `awaiting_approval`; if none, say so and stop.
2. Set the handoff's `status: approved` and `approved_on: <today>`; add the stage to `gates_passed` in `STATE.md`; log it.
3. Advance `stage` to the next stage of the mode (skipping `ui` when there is no UI), `stage_status: pending`.
4. Say what the next stage is and which adapter runs it, then run it (step 4 above) unless the user said to wait.

### `resume`

For a new session: read `STATE.md` and the front matter plus summary section of every approved handoff, then give the user a short recap (goal, mode, where we are, what's next) and continue as with no argument.

### `mode <quick|feature|product>`

Upgrade the mode in `STATE.md` and log why. Stages the new mode adds that sit before the current stage are run next, in order, before continuing. Refuse a downgrade and say why.

### `discover [problem]` (start from a problem)

Research whether a problem is worth solving. The rest of `$ARGUMENTS` after `discover` is the problem, typed or dictated: pull out the problem, who has it, and any notes or links the user gave.

1. **No problem given**: ask "What problem should I research, and who has it?" and wait.
2. **Vague problem** (no clear who or what hurts): ask at most two short questions, then go on with what you have.
3. **No `.conductor/` yet**: if the current folder is not a project (the home folder, Desktop, Downloads, or a folder holding unrelated projects), propose `~/Projects/<short-name>` and use it on the user's yes. Then create `.conductor/` there from the templates with `project` (a short name from the problem), `goal` (the problem in one line), `stage: discover`, and `mode: undecided` (set at the discover gate, step 6).
4. **`.conductor/` exists**: run discover inside it (preconditions: none) and keep its mode.
5. **Run the stage** with the adapter from `config.yaml` (default `crewai:discover_crew`; how to run it, check its keys and fall back: `references/adapters.md`). Write the user's own words into the brief's `context` so nothing they said is lost.
6. **Gate**: show the recommendation, confidence and the 3–5 strongest signals, link the brief and `research/`. If `mode` is `undecided`, ask in the same question how to continue: stop here, **feature** (from brainstorm) or **product** (all stages). On their answer, set the mode and continue as with `approve`.

### `<stage>` (e.g. `/conductor spec`)

Jump to that stage. If its preconditions are not met, name the missing approved handoff and ask whether to run it first or proceed anyway (log the override in `STATE.md` as a blocker note). Then run it as in step 4.
