---
project: <name>
goal: <one line: what we are building and for whom>
mode: feature            # quick | feature | product | undecided (discover-first runs, set at the discover gate)
stage: brainstorm        # current stage key
stage_status: pending    # pending | in_progress | awaiting_approval
gates_passed: []         # e.g. [{stage: brainstorm, on: 2026-12-14}]
skipped: []              # e.g. [{stage: ui, reason: no UI}]
preview_url:             # set by the ui stage
milestone:               # product mode (GSD)
phase:                   # product mode (GSD)
blockers: []
started_on: <YYYY-MM-DD>
---

# Conductor state

## Shape notes

<!-- Quick mode only: the answers from shape-lite. -->

## Log

<!-- One line per event, newest last: date · stage · what happened. -->
- <YYYY-MM-DD> · start · mode <mode> chosen: <reason>
