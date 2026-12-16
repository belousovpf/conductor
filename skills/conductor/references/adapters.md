# Adapters

An adapter is how Conductor runs one framework part for a stage. The stage → adapter map lives in the project's `.conductor/config.yaml` (`adapters:`); swap an entry there to change which part runs. This file is the only place that knows framework commands and paths: when a framework changes, fix the entry here and nothing above it moves.

## Two ways to run an adapter

- **Invoke**: model-invocable skills (Superpowers, GSD, `ui-proposals`, `code-review`, plugin skills like `product-management:*`, `design:*`). Call them with the Skill tool by the id in `config.yaml`.
- **Read and follow**: Matt Pocock's skills are user-invoked only (`disable-model-invocation: true`), so the Skill tool cannot start them. Read the file `~/.claude/skills/<name>/SKILL.md` (and any file it points to) and follow it in place as if it had been invoked. This applies to `grill-me`, `grill-with-docs`, `to-spec`, `to-tickets`, `implement`, and any other skill whose front matter has `disable-model-invocation: true`; check the front matter when unsure.

If an adapter's skill is missing, say which one, propose the nearest installed alternative, and let the user choose.

## Briefing every adapter

Before running an adapter, give it:

1. The stage goal (one line from [`stages.md`](stages.md)).
2. Its inputs: the approved handoff files the stage needs.
3. Where its output goes (below), and that it stops when its artifact is written. The next stage is Conductor's call, so the adapter's own "next step" (e.g. brainstorming → writing-plans, writing-plans → execution choice) is skipped; raise the Conductor gate instead.

## Framework specifics

### Superpowers

- `brainstorming` saves a design doc to `docs/superpowers/specs/YYYY-MM-DD-<topic>-design.md` and then invokes `writing-plans`. Let it write the design doc, stop before `writing-plans`, and write `01-idea/IDEA.md` linking to the design doc.
- `writing-plans` honors a user preference for plan location: tell it to save to `.conductor/05-plan/plans/YYYY-MM-DD-<feature>.md`. It ends by asking which execution approach to use; that choice belongs to the build stage (default: subagent-driven).
- `subagent-driven-development` / `executing-plans`: point them at the approved plan in `.conductor/05-plan/plans/`; after each task, write `07-build/log/<task-id>.md`.
- `finishing-a-development-branch`: it offers merge / PR / keep / discard. Present those options to the user; never pick one on their behalf.

### Matt Pocock's skills (read and follow)

- `grill-me` / `grill-with-docs`: relentless interview. Point `grill-with-docs`' glossary and ADRs at `.conductor/02-shape/GLOSSARY.md` and `.conductor/02-shape/decisions/`.
- `to-spec` publishes to the project's issue tracker by default. Under Conductor the spec goes to `.conductor/03-spec/SPEC.md`; publish to a tracker as well only when `config.yaml` has a tracker set.
- `to-tickets` writes one file per ticket locally, or to a real tracker. Under Conductor: one `06-backlog/BACKLOG.md` listing every ticket with its blocking edges (plus `06-backlog/tickets/*.md` if it wants per-ticket files).

### GSD (Product mode)

- GSD keeps its native `.planning/` folder (PROJECT, REQUIREMENTS, ROADMAP, STATE, per-phase PLAN / SUMMARY / VERIFICATION). Leave it where GSD wants it.
- Mirror after each GSD step: `.planning/ROADMAP.md` → `05-plan/ROADMAP.md`; phase `PLAN.md` files → `05-plan/plans/`; phase `SUMMARY.md` → `07-build/log/`; `VERIFICATION.md` / UAT results → `08-verify/VERIFICATION.md`. Mirror means a short handoff with front matter that links to the native file and summarizes it.
- Feed GSD the approved `.conductor/` handoffs as its input (BRIEF, SPEC, UI-PROPOSAL) so `gsd:new-project` / `gsd:discuss-phase` don't re-ask what shaping already settled.
- `STATE.md` tracks the current GSD milestone and phase under `milestone:` / `phase:`.

### CrewAI crews (`crewai:<name>`)

A crew is a separate Python program in `<crews_home>/<name>/` (`crews_home` from `config.yaml`) that runs on its own API keys and model bill, outside this session. Its README says what it needs and produces.

1. Check `<crews_home>/<name>/run.sh` and `<crews_home>/<name>/.env` exist. If either is missing, say so in one line (for `.env`: copy `.env.example` to `.env` and paste the keys yourself), then run the stage with the Conductor-native adapter. Keys never go through the chat, and you never read or print `.env`.
2. Write the brief to `.conductor/<stage folder>/crew-brief.json`. For `discover_crew`: `problem`, `audience`, `context` (the user's own notes and links), and `output_path` = the absolute path of the stage's handoff (e.g. `.conductor/00-discover/OPPORTUNITY.md`).
3. Run `bash <crews_home>/<name>/run.sh <brief path>` in the background (a run takes several minutes) and wait for it to finish.
4. Success is the handoff file existing with its front matter. `crewai run` can exit 0 after a failure, so check the file and look for "error" in the output, not only the exit code. On failure, show the user the error in a line or two (a bad key, no credits, a search quota), then run the stage with the Conductor-native adapter and log the fallback in `STATE.md`.
5. Read the draft and its `research/` folder, check a few cited URLs actually support their claims, fill in `inputs`, and note in `## Open questions` anything the crew's reviewer left unresolved. Then raise the gate as usual.

### Conductor-native stages (discover, ui refine, ship release notes, learn)

Run the helper skills named in `stages.md`, then write the handoff yourself.

### Tracker

`config.yaml` `tracker: jira` → mirror the backlog with the `jira-issue` skill (its own rules for project, fields and sprint apply). `tracker: none` → markdown in the repo only.
