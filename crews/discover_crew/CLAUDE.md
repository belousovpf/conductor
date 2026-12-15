# CLAUDE.md

Claude Code loads this file and ignores `AGENTS.md`. The import below pulls in the
shared CrewAI guidance so every coding assistant works from the same instructions.
Keep shared conventions in `AGENTS.md`; add Claude-specific notes under the import.

@AGENTS.md

## Project notes (Conductor)

This crew is Conductor's discover-stage adapter and runs locally. Keep it local:
use `crewai login`, tracing (`CREWAI_TRACING_ENABLED=true`), `crewai eval` (which turns
tracing on) and `crewai deploy` only when the user asks for them in chat. They upload
prompts, research topics and results to CrewAI AMP.

Run it with `bash run.sh <brief.json>`; offline tests with
`python -m uv run --python 3.13 --with pytest pytest -q tests`.
