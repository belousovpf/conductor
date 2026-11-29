# Conductor — a meta-framework over GSD, Superpowers & Matt Pocock's skills (v0.1 vision)

Nov 29, 2026 · Petr · Living version: https://claude.ai/artifact/TqpY7iJWY3Qh35zPYsZbH6

## Vision

Conductor is a thin layer of skills that owns the software lifecycle end to end, from raw idea to production and feedback, and hands each stage to the framework that does it best. It does not reimplement GSD, Superpowers or Matt Pocock's skills. It decides which one runs, in what order, and what it hands to the next.

**The problem.** Each framework covers a slice of the lifecycle well, with its own commands, folders and vocabulary. Used together, they collide: three planning formats, three places specs live, no shared state. None starts at the product question (should we build this?) or ends at the release and its feedback.

**Principles**

1. **Own the lifecycle and the state; delegate the craft.** Conductor keeps the map and the handoff files. Frameworks do the work inside a stage.
2. **One source of truth.** Every stage reads and writes a single `.conductor/` folder through fixed handoff contracts, whatever framework ran.
3. **A human gate at every stage boundary.** Nothing moves to the next stage without an explicit yes (borrowed from Superpowers).
4. **Ceremony scales with the size of the work.** A bug fix skips brainstorming; a new product does not skip anything.
5. **Fresh context per unit of execution.** Each task runs in a clean sub-agent context (borrowed from GSD).
6. **Adapters are swappable.** These frameworks change monthly; a stage's adapter can be replaced without touching the rest.
7. **Product-first bookends.** Conductor adds what none of the three has: idea validation up front, release and feedback loop at the end.

## The three frameworks compared

They overlap in the middle (spec, plan, build) but each has a distinct strength: Pocock aligns, Superpowers disciplines, GSD orchestrates.

| | Matt Pocock's skills | Superpowers (obra) | GSD — Get Shit Done |
| --- | --- | --- | --- |
| Core idea | The agent interviews you until you share one understanding | Skills auto-trigger and enforce engineering discipline | Context engineering: each phase gets a clean context to stop quality decay |
| Unit of work | A change or feature | A feature, sized spike / bounded / architectural | A project → milestones → phases → plans |
| Lifecycle | grill-me → to-spec → to-tickets → implement (TDD) → code-review | brainstorming → spec → writing-plans → subagent-driven dev or executing-plans → review → finishing branch | new-project → discuss → plan → execute → verify → audit / complete milestone |
| Key artifacts | Spec, tickets in your tracker, GLOSSARY.md, ADRs | `docs/superpowers/specs`, `docs/superpowers/plans/YYYY-MM-DD-*.md` | `.planning/` PROJECT, REQUIREMENTS, ROADMAP, STATE, per-phase PLAN / SUMMARY / VERIFICATION |
| Best at | Alignment and domain language; works outside code too | TDD, debugging, review, git worktrees, human approval gates | Multi-phase roadmaps, parallel execution, resuming state across sessions |
| Weak at | Long multi-session orchestration (wayfinder is new) | Project-level roadmap and progress state | Lightweight, conversational shaping; strict TDD |
| Entry | `/grill-me`, `/to-spec`, `/to-tickets` | Automatic (skill triggers) | `/gsd:*` commands |

None of the three covers market validation before the idea, or release, monitoring and user feedback after the merge. Those are Conductor's own stages.

Sources: [GSD FAQ](https://www.mintlify.com/gsd-build/get-shit-done/reference/faq) · [Matt Pocock's Skills](https://claude.com/plugins/mattpocock-skills) · [grill-me](https://aihero.dev/skills-grill-me) · [Superpowers writing-plans](https://www.skills.sh/obra/superpowers/writing-plans) · [Superpowers brainstorming](https://mcpservers.org/agent-skills/obra/brainstorming)

## The shared lifecycle spine

All three frameworks follow the same middle arc — align, specify, plan, build, verify — so Conductor uses that arc as its spine and adds a product stage at each end, plus a UI proposal before planning.

```mermaid
flowchart LR
    D["Discover<br/><small>Conductor</small>"]:::own --> B["Brainstorm<br/><small>Superpowers</small>"]
    B --> S["Shape<br/><small>grill-me</small>"]
    S --> SP["Specify<br/><small>to-spec</small>"]
    SP --> UI["UI proposal<br/><small>Conductor</small>"]:::own
    UI --> P["Plan<br/><small>GSD or Superpowers</small>"]
    P -- approved plan --> BL["Backlog<br/><small>tickets</small>"]
    BL --> BU["Build<br/><small>GSD + Superpowers TDD</small>"]
    BU --> V["Verify<br/><small>review + UAT</small>"]
    V --> SH["Ship<br/><small>PR + release</small>"]
    SH --> L["Learn<br/><small>Conductor</small>"]:::own
    L -- feedback seeds the next idea --> D
    classDef own fill:#e3eefc,stroke:#2f6fd6,stroke-width:2px
```

Highlighted stages are Conductor's own. There is a human gate at every arrow. The first half decides what and why; the second half delivers it. Learn feeds Discover, so each release starts the next cycle.

## Architecture

Conductor has four layers: a router you talk to, a core that holds state and gates, stage skills, and adapters that wrap each framework.

```mermaid
flowchart TB
    R["/conductor router<br/><small>reads STATE.md, picks the mode, starts the next stage</small>"]
    R --> SK["Stage skills<br/><small>/c:discover to /c:learn, 11 skills</small>"]
    R --> ST["State: .conductor/<br/><small>one handoff file per stage, STATE.md + front matter</small>"]
    R --> G["Gates<br/><small>/c:approve at each boundary</small>"]
    SK -- each stage calls one adapter, which writes its handoff to state --> A1["Superpowers<br/><small>brainstorm, plans, TDD, review, ship</small>"]
    SK --> A2["Pocock skills<br/><small>grill-me, to-spec, to-tickets, review</small>"]
    SK --> A3["GSD<br/><small>roadmap, phases, parallel execution</small>"]
    SK --> A4["Conductor-native<br/><small>discover, UI, release, learn</small>"]
```

Runs on: Claude Code sub-agents · git worktrees · Jira via Atlassian (optional) · your CI and deploy.

Only the adapter layer knows framework commands and file paths. When GSD or Superpowers changes, you rewrite one adapter and nothing above it moves.

## Stage-by-stage routing

Each stage goes to the framework strongest at it: Superpowers diverges, Pocock converges, GSD orchestrates, and Conductor fills the product bookends itself.

| # | Stage | Delegates to | Why this one | Handoff out |
| --- | --- | --- | --- | --- |
| 0 | Discover | Conductor-native, with product-management skills (synthesize-research, competitive-brief) | No framework validates the problem; this is where social-media and market signals come in | `OPPORTUNITY.md` |
| 1 | Brainstorm | Superpowers `brainstorming` | Explores context and proposes 2–3 approaches before converging | `IDEA.md` |
| 2 | Shape | Pocock `grill-me` / `grill-with-docs` | Relentless interview closes every branch of the decision tree; builds the glossary and ADRs | `BRIEF.md`, `GLOSSARY.md`, ADRs |
| 3 | Specify | Pocock `to-spec` (or `write-spec` for a PM-style PRD) | Turns the grilled conversation straight into a spec with acceptance criteria | `SPEC.md` |
| 4 | UI proposal | Conductor-native, with `frontend-design`, `design-critique`, `accessibility-review`, `design-handoff`; mockups on a Claude Design canvas or as HTML prototypes in the repo | None of the three shows you the UI before code; a picture catches misunderstandings a spec hides | `UI-PROPOSAL.md` + preview link |
| 5 | Plan | GSD `new-project` + `plan-phase` for projects; Superpowers `writing-plans` for a single feature | GSD is best at roadmap → phases; Superpowers writes bite-sized, testable task plans | `ROADMAP.md`, `plans/*.md` |
| 6 | Backlog | Pocock `to-tickets`, optionally mirrored to Jira via Atlassian `spec-to-backlog` | Epics → stories → tasks, linked back to the spec and screens | `BACKLOG.md` (with tracker keys if mirrored) |
| 7 | Build | GSD `execute-phase` as the runner; each task runs Superpowers `test-driven-development` in a fresh sub-agent and git worktree | GSD parallelises in clean contexts; Superpowers enforces red-green-refactor | Commits + per-task summary |
| 8 | Verify | Superpowers `requesting-code-review` + `verification-before-completion`; Pocock `code-review` for spec compliance; GSD `verify-work` for manual UAT against the approved screens | Three different checks: code quality, matches the spec and UI, works for a human | `VERIFICATION.md` |
| 9 | Ship | Superpowers `finishing-a-development-branch` → PR; Conductor-native release skill (changelog, go / no-go checklist) | Frameworks stop at the merge; production needs a go / no-go | `RELEASE.md` |
| 10 | Learn | Conductor-native, with `metrics-review` and feedback synthesis | Closes the loop: what users did and said feeds the next Discover | `LEARNINGS.md` |

### How the UI proposal stage works

Between the spec and the plan, Conductor shows you what it would build before any code is written. You pick a direction; only then does planning start.

1. **Map the screens.** Read the user stories and acceptance criteria in `SPEC.md`; list every screen and its states (empty, loading, error, success).
2. **Propose 2–3 directions.** Low-fidelity wireframes that differ in layout and flow, not polish, each with a one-line rationale and its trade-off.
3. **Publish a preview link.** All options go on one page with its own link, private until you share it, that opens on any device — for example [Car Check Record Pages](https://claude.ai/artifact/Gr1gM8ppBBAnMkY2qVV9A1). Conductor posts the link in chat and writes it to `STATE.md`.
4. **Gate: you choose.** Open the link, compare, then pick one, mix parts, or send it back. Nothing goes further without your yes.
5. **Refine the chosen one.** High-fidelity screens in your design system, with a clickable prototype for the main flow, published as a new version at the same link so the URL never changes.
6. **Self-review.** Run a design critique and a WCAG AA accessibility check, and fix what they find.
7. **Hand off.** Write `UI-PROPOSAL.md` with `preview_url` in its front matter: the chosen direction, the screens mapped to stories, and a component spec (states, tokens, breakpoints). The same link is attached to the epic and shown by `/c:status`; Plan turns the spec into UI tasks and Verify checks the build against the screens at that link.

The stage is skipped automatically when the work has no UI (an API, a CLI, infrastructure). In Quick mode it runs only for visible changes, with one option instead of three.

## Artifact and state contract

Every stage ends by writing one handoff file into `.conductor/`, so the next stage never needs to know which framework ran before it. Frameworks keep writing their native files; the adapter exports a Conductor handoff on top.

```
.conductor/
  STATE.md            # current stage, mode, gates passed, blockers
  config.yaml         # adapter per stage, tracker, default mode
  00-discover/OPPORTUNITY.md
  01-idea/IDEA.md
  02-shape/BRIEF.md
  02-shape/GLOSSARY.md
  02-shape/decisions/ADR-001-*.md
  03-spec/SPEC.md
  04-ui/options/          # the 2-3 proposed directions
  04-ui/UI-PROPOSAL.md    # chosen direction, screens, spec, preview_url
  05-plan/ROADMAP.md
  05-plan/plans/*.md
  06-backlog/BACKLOG.md   # epic > story > task
  07-build/log/*.md       # one summary per task
  08-verify/VERIFICATION.md
  09-release/RELEASE.md
  10-learn/LEARNINGS.md
```

Each handoff file opens with the same front matter: `stage`, `status` (draft / approved), `produced_by` (e.g. `superpowers:brainstorming`), `approved_on`, and `inputs` (the files it was built from). The router reads only `STATE.md` and front matter to decide what comes next.

**Mapping native outputs.** GSD's `.planning/` stays where GSD wants it; the adapter mirrors `ROADMAP.md` and phase summaries into `05-plan/` and `07-build/`. Superpowers is pointed at `.conductor/03-spec` and `.conductor/05-plan/plans` through its plan-location preference. Pocock's setup skill is pointed at the same docs path. Mockups live in `04-ui/`, or as a link to the design canvas.

## Modes by work size

The router picks one of three modes at the start; a mode can be upgraded mid-flight when hidden complexity shows up, never downgraded.

| Mode | Use when | Stages that run | Main engines |
| --- | --- | --- | --- |
| Quick | A bug or small change, under a day | Shape (lite, in chat) → UI proposal (one option, only for visible changes) → Build → Verify → Ship | `grill-me`, Superpowers TDD + debugging, GSD `quick` |
| Feature | A feature in an existing product, a few days to two weeks | Brainstorm → Shape → Specify → UI proposal → Plan → Backlog → Build → Verify → Ship | Superpowers + Pocock |
| Product | A new app or multi-milestone work | All eleven stages, with milestones and phases | GSD roadmap and execution, plus everything above |

In every mode the human gate stays: a shorter artifact never means skipping the approval.

## Skill catalogue for v1

One entry point, one skill per stage, three control skills. You mostly type `/conductor` and approve gates; the stage skills are there when you want to jump.

| Command | What it does |
| --- | --- |
| `/conductor` | Router: reads `STATE.md`, picks or confirms the mode, says what's next and starts it |
| `/c:discover` | Gathers signals (social feedback, competitors, research notes) into an opportunity brief |
| `/c:brainstorm` | Runs Superpowers brainstorming, writes `IDEA.md` |
| `/c:shape` | Runs grill-me on the idea, writes the brief, glossary and ADRs |
| `/c:spec` | Runs to-spec, writes `SPEC.md` with goals, non-goals and acceptance criteria |
| `/c:ui` | Proposes 2–3 UI directions on a page you open by link, refines the one you pick, writes `UI-PROPOSAL.md` |
| `/c:plan` | GSD roadmap (product mode) or Superpowers writing-plans (feature mode) |
| `/c:backlog` | Writes epics, stories and tasks to `BACKLOG.md`; optionally mirrors them to Jira |
| `/c:build` | Executes the plan task by task: fresh sub-agent, worktree, TDD |
| `/c:verify` | Code review, spec-compliance review and manual UAT against the approved screens |
| `/c:ship` | Opens the PR, writes release notes and the go / no-go checklist |
| `/c:learn` | Reviews post-release metrics and feedback, seeds the next Discover |
| `/c:status` | Shows stage, mode, gates passed and open blockers |
| `/c:approve` | Records the human gate for the current stage and advances it |
| `/c:resume` | Restores context in a new session from `STATE.md` |

Under the hood each stage skill is a short SKILL.md with three parts: preconditions (which handoff must be approved), the adapter call, and the handoff it must write.

## MVP build plan

Start with feature mode end to end, because it exercises all three frameworks' best parts without GSD's full project ceremony.

1. **Skeleton.** `/conductor` router, `STATE.md`, `config.yaml`, the handoff template and `/c:approve`. Test on one real feature.
2. **Feature-mode adapters.** Brainstorm, shape, spec, UI proposal, plan (Superpowers), build, verify, ship, using the skills already installed.
3. **Backlog.** `/c:backlog` writes markdown in the repo; optional Jira mirror through the Atlassian connector.
4. **Product mode.** GSD adapter and the `.planning/` ↔ `.conductor/` mirror; milestones in `STATE.md`.
5. **Bookends.** `/c:discover` and `/c:learn`, wired to social-feedback signal gathering and metrics.
6. **Package.** Ship it as one plugin that declares the three frameworks as dependencies.

## Decisions

| Topic | Decision |
| --- | --- |
| Name | Conductor |
| Source of truth | This private GitHub repo. All Conductor markdown (this vision, the skills, templates and every project's `.conductor/` files) lives here; Jira is optional and only mirrors the backlog when a project uses it. |
| Trigger conflicts | Ride on Superpowers' auto-start: when its brainstorming fires, Conductor records it as stage 1 in `STATE.md` and takes over. If it fires mid-flow, the router checks `STATE.md` and folds it into the current stage or opens a new Feature run, so nothing runs twice. |
| Production target | For now `/c:ship` stays stack-neutral: PR, release notes and a go / no-go checklist run by hand. CI and deploy adapters (e.g. GitHub Actions, Vercel) get added when a real project needs them. |
| Version pinning | Track the latest release of GSD, Superpowers and Pocock's skills. When an update breaks a stage, fix that one adapter. |

## Open questions

- [ ] Runtime: Claude Code only, or also Codex / Cursor like GSD?
