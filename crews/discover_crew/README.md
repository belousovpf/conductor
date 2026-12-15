# Discover crew

A [CrewAI](https://github.com/crewAIInc/crewAI) flow that researches a problem on the open web and drafts `OPPORTUNITY.md` for Conductor's **discover** stage. It runs outside Claude Code, on its own API keys, so it can also run unattended (for example on a schedule).

```
community researcher ─┐
                      ├─► strategist writes brief ─► skeptic reviews ─► save
competitor analyst  ──┘            ▲                      │
                                   └──── revise (max 1) ◄──┘ (if weak)
```

| Agent | Model (default) | Tools | Produces |
|---|---|---|---|
| Community researcher | `anthropic/claude-haiku-5-5` | Serper web search, page reader | 8–15 signals with strength, date and URL; counter-evidence |
| Competitor analyst | `anthropic/claude-haiku-5-5` | Serper web search, page reader | Alternatives table, gaps, market signals |
| Strategist | `anthropic/claude-sonnet-5-5` | none | The brief, in Conductor's discover sections, with a go / no-go |
| Skeptic | `anthropic/claude-sonnet-5-5` | none | `APPROVED` or `REVISE` with concrete issues |

The two researchers run in parallel. Prompts live in `src/discover_crew/config/agents.yaml` and `tasks.yaml`; the flow is in `src/discover_crew/main.py`.

## Setup (once)

1. Install uv and the Python it needs (CrewAI requires Python 3.10–3.13):

   ```powershell
   python -m pip install --user uv
   ```

2. Copy `.env.example` to `.env` and paste your keys: `ANTHROPIC_API_KEY` and `SERPER_API_KEY` (free tier at serper.dev). `.env` is git-ignored.

## Run

Write a brief, for example `brief.json`:

```json
{
  "problem": "Small car dealers can't quickly check a used car's history before buying at auction",
  "audience": "Independent used-car dealers in the EU",
  "context": "Optional notes: what you've seen yourself, links, constraints",
  "output_path": "C:/Users/me/Projects/my-idea/.conductor/00-discover/OPPORTUNITY.md"
}
```

Then:

```powershell
bash run.sh brief.json
```

Output: the brief at `output_path` (default `output/OPPORTUNITY.md`) with Conductor front matter in `status: draft`, plus the raw research in a `research/` folder next to it (`community.md`, `competitors.md`, `review.md`).

Conductor runs this for you when a project's `.conductor/config.yaml` has `discover: crewai:discover_crew`.

## Settings (`.env`)

- `RESEARCH_MODEL`, `STRATEGY_MODEL`: any CrewAI model string.
- `MAX_REVISIONS`: how many times the skeptic can send the brief back (default 1).
- `CREWAI_TRACING_ENABLED=false` and `OTEL_SDK_DISABLED=true` keep runs local: tracing uploads prompts and results to CrewAI's cloud (AMP), and telemetry sends anonymous usage counts. Change them if you want those.

## Cost

One run: about 12+ web searches and roughly 10–30 model calls (mostly Haiku). Check your Anthropic usage after the first run to know your per-run cost.

## Tests

Offline routing tests (agents stubbed, no keys, no cost):

```powershell
python -m uv run --python 3.13 --with pytest pytest -q tests
```
