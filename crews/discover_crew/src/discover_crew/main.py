#!/usr/bin/env python
"""Conductor discover crew.

Researches a problem on the open web and writes a draft OPPORTUNITY.md for
Conductor's discover stage (stage 0).

Run:  uv run kickoff <brief.json | JSON string>
Brief fields: problem (required), audience, context, output_path.
"""
import json
import os
import sys
from datetime import date
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel

from crewai import LLM, Agent, Crew, Task
from crewai.flow import Flow, and_, listen, or_, router, start
from crewai_tools import ScrapeWebsiteTool, SerperDevTool

CONFIG = Path(__file__).parent / "config"
AGENTS = yaml.safe_load((CONFIG / "agents.yaml").read_text(encoding="utf-8"))
TASKS = yaml.safe_load((CONFIG / "tasks.yaml").read_text(encoding="utf-8"))

RESEARCH_MODEL = os.getenv("RESEARCH_MODEL", "anthropic/claude-haiku-5-5")
STRATEGY_MODEL = os.getenv("STRATEGY_MODEL", "anthropic/claude-sonnet-5-5")
MAX_REVISIONS = int(os.getenv("MAX_REVISIONS", "1"))


class DiscoverState(BaseModel):
    problem: str = ""
    audience: str = "not specified; infer it from the research"
    context: str = "none"
    output_path: str = "output/OPPORTUNITY.md"
    community: str = ""
    competitors: str = ""
    draft: str = ""
    review_notes: str = ""
    revisions: int = 0
    approved_by_reviewer: bool = False


def _fill(text: str, values: dict) -> str:
    for key, value in values.items():
        text = text.replace("{" + key + "}", str(value))
    return text


def _run(agent_key: str, task_key: str, values: dict, model: str, tools=None) -> str:
    """Run one agent on one task as a single-task crew (fresh objects every call)."""
    spec = {k: _fill(v, values) for k, v in AGENTS[agent_key].items()}
    agent = Agent(
        **spec,
        llm=LLM(model=model, timeout=180, max_tokens=8000),
        tools=tools or [],
        inject_date=True,
        max_iter=20,
    )
    task = Task(
        description=_fill(TASKS[task_key]["description"], values),
        expected_output=_fill(TASKS[task_key]["expected_output"], values),
        agent=agent,
        markdown=True,
    )
    return Crew(agents=[agent], tasks=[task]).kickoff().raw


class DiscoverFlow(Flow[DiscoverState]):
    def _values(self) -> dict:
        s = self.state
        return {
            "problem": s.problem,
            "audience": s.audience,
            "context": s.context,
            "community": s.community,
            "competitors": s.competitors,
            "draft": s.draft,
            "revision_notes": (
                "=== Reviewer feedback to address in this revision ===\n" + s.review_notes
                if s.review_notes
                else ""
            ),
        }

    @start()
    def research_community(self):
        if not self.state.problem.strip():
            raise ValueError("The brief needs a 'problem'.")
        print("[discover] community research started")
        self.state.community = _run(
            "community_researcher", "community_signals", self._values(),
            RESEARCH_MODEL, [SerperDevTool(), ScrapeWebsiteTool()],
        )

    @start()
    def research_competitors(self):
        if not self.state.problem.strip():
            raise ValueError("The brief needs a 'problem'.")
        print("[discover] competitor research started")
        self.state.competitors = _run(
            "competitor_analyst", "competitor_scan", self._values(),
            RESEARCH_MODEL, [SerperDevTool(), ScrapeWebsiteTool()],
        )

    @listen(and_(research_community, research_competitors))
    def write_brief(self):
        print("[discover] writing the opportunity brief")
        self.state.draft = _run("strategist", "synthesis", self._values(), STRATEGY_MODEL)

    @router(or_(write_brief, "brief_revised"))
    def review_brief(self) -> Literal["ready", "needs_work"]:
        print("[discover] skeptic review")
        notes = _run("skeptic", "review", self._values(), STRATEGY_MODEL)
        self.state.review_notes = notes
        approved = "VERDICT: APPROVED" in notes.upper()
        self.state.approved_by_reviewer = approved
        if approved or self.state.revisions >= MAX_REVISIONS:
            return "ready"
        return "needs_work"

    @router("needs_work")
    def revise_brief(self) -> Literal["brief_revised"]:
        self.state.revisions += 1
        print(f"[discover] revising the brief (round {self.state.revisions})")
        self.state.draft = _run("strategist", "synthesis", self._values(), STRATEGY_MODEL)
        return "brief_revised"

    @listen("ready")
    def save_brief(self):
        s = self.state
        out = Path(s.output_path).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        reviewer = "approved" if s.approved_by_reviewer else "open issues remain (see below)"
        front = (
            "---\n"
            "stage: discover\n"
            "status: draft\n"
            "produced_by: crewai:discover_crew\n"
            "approved_on:\n"
            "inputs: []\n"
            f"native_files: [{out.with_name('research').as_posix()}/]\n"
            f"generated_on: {date.today().isoformat()}\n"
            f"models: {{research: {RESEARCH_MODEL}, strategy: {STRATEGY_MODEL}}}\n"
            f"reviewer: {reviewer}\n"
            "---\n\n"
        )
        body = f"# Discover: {s.problem}\n\n{s.draft.strip()}\n"
        if not s.approved_by_reviewer:
            body += "\n## Reviewer notes (unresolved)\n\n" + s.review_notes.strip() + "\n"
        out.write_text(front + body, encoding="utf-8")

        research = out.with_name("research")
        research.mkdir(exist_ok=True)
        (research / "community.md").write_text(s.community, encoding="utf-8")
        (research / "competitors.md").write_text(s.competitors, encoding="utf-8")
        (research / "review.md").write_text(s.review_notes, encoding="utf-8")
        print(f"[discover] saved {out}")
        return str(out)


def _load_brief(arg: str) -> dict:
    path = Path(arg).expanduser()
    if path.suffix == ".json" and path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return json.loads(arg)


def kickoff():
    if len(sys.argv) < 2:
        print('Usage: uv run kickoff <brief.json | \'{"problem": "..."}\'>', file=sys.stderr)
        sys.exit(2)
    brief = _load_brief(sys.argv[1])
    allowed = {"problem", "audience", "context", "output_path"}
    DiscoverFlow().kickoff(inputs={k: v for k, v in brief.items() if k in allowed and v})
    # Returns None on purpose: the console script exits with kickoff()'s return value.


def plot():
    print(DiscoverFlow().plot("discover_flow", show=False))


if __name__ == "__main__":
    kickoff()
