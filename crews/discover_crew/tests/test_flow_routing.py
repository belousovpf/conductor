"""Offline routing tests: agents are stubbed, so no API keys or tokens are used."""
from pathlib import Path

import discover_crew.main as m


def _stub(verdicts):
    calls = []

    def fake_run(agent_key, task_key, values, model, tools=None):
        calls.append(task_key)
        if task_key == "review":
            return verdicts.pop(0) if verdicts else "VERDICT: REVISE\n## Issues\n1. x"
        return f"## {task_key} output"

    return calls, fake_run


def _kick(tmp_path, monkeypatch, verdicts):
    calls, fake = _stub(list(verdicts))
    monkeypatch.setattr(m, "_run", fake)
    out = tmp_path / ".conductor" / "00-discover" / "OPPORTUNITY.md"
    m.DiscoverFlow().kickoff(inputs={"problem": "test problem", "output_path": str(out)})
    return calls, out


def test_approved_first_time(tmp_path, monkeypatch):
    calls, out = _kick(tmp_path, monkeypatch, ["VERDICT: APPROVED\n## Issues\nnone"])
    assert sorted(calls[:2]) == ["community_signals", "competitor_scan"]
    assert calls[2:] == ["synthesis", "review"]
    text = out.read_text(encoding="utf-8")
    assert text.startswith("---\nstage: discover\nstatus: draft\n")
    assert "reviewer: approved" in text
    assert "Reviewer notes (unresolved)" not in text
    for name in ("community.md", "competitors.md", "review.md"):
        assert (out.parent / "research" / name).exists()


def test_one_revision_then_stop(tmp_path, monkeypatch):
    calls, out = _kick(tmp_path, monkeypatch, [])  # skeptic always says REVISE
    assert calls[2:] == ["synthesis", "review", "synthesis", "review"]
    text = out.read_text(encoding="utf-8")
    assert "open issues remain" in text
    assert "## Reviewer notes (unresolved)" in text


def test_missing_problem_fails(tmp_path, monkeypatch):
    _, fake = _stub([])
    monkeypatch.setattr(m, "_run", fake)
    try:
        m.DiscoverFlow().kickoff(inputs={"output_path": str(tmp_path / "x.md")})
    except Exception as e:  # noqa: BLE001
        assert "problem" in str(e)
    else:
        raise AssertionError("expected a missing-problem error")
    assert not Path(tmp_path / "x.md").exists()
