# Conductor

A meta-framework of Claude Code skills that runs the whole software lifecycle — discover, brainstorm, shape, specify, UI proposal, plan, backlog, build, verify, ship, learn — and hands each stage to the framework that does it best: [GSD](https://github.com/gsd-build/get-shit-done), [Superpowers](https://github.com/obra/superpowers) and [Matt Pocock's skills](https://github.com/mattpocock/skills).

## Why

GSD, Superpowers and Pocock's skills (grill-me and friends) each approach a project differently and split it into different stages. Each is strong at some stages and weak at others, and used together they collide. Conductor is the layer above them: for each stage of creating a project it picks the part of one framework that is really needed there, and passes the result on through a single `.conductor/` folder, with a human approval gate at every stage.

This repo is the source of truth for Conductor: the vision, the skills, templates and handoff contracts.

- [Vision (v0.1)](docs/VISION.md)
- [The `/conductor` skill](skills/conductor/SKILL.md)
- [Discover crew](crews/discover_crew/README.md): a CrewAI web-research crew that drafts `OPPORTUNITY.md` (set `discover: crewai:discover_crew` in a project's `.conductor/config.yaml`)

## Install

Copy `skills/conductor` into `~/.claude/skills/`:

```powershell
Copy-Item -Recurse -Force skills/conductor "$HOME/.claude/skills/conductor"
```

To research a problem before building anything, type `/conductor discover` followed by the problem in your own words (typed or dictated); the discover crew researches it and you decide afterwards whether to go on. Or, in any project, type `/conductor` — or start straight in a mode with `/conductor quick`, `/conductor feature` or `/conductor product` (optionally followed by the idea). Other subcommands: `status`, `approve`, `resume`, `mode <quick|feature|product>`, or a stage name (`/conductor spec`).

Needs Superpowers, GSD and Matt Pocock's skills installed; the UI, product and design stages also use `ui-proposals`, `frontend-design`, `design:*` and `product-management:*` skills.

## Status

MVP step 1 done: the `/conductor` router with `STATE.md`, `config.yaml`, the handoff template and the approve gate, plus stage and adapter references for all eleven stages (subcommands of one skill instead of separate `/c:*` skills). Next: test Feature mode end to end on one real feature.
