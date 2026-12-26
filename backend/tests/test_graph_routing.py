from app.agents.graph import _after_citation_guard
from app.core.config import settings


def test_revises_when_issues_and_budget_remains():
    state = {"citation_issues": ["sorun"], "revision_count": 0}
    assert _after_citation_guard(state) == "revise"


def test_proceeds_when_clean():
    state = {"citation_issues": [], "revision_count": 0}
    assert _after_citation_guard(state) == "proceed"


def test_proceeds_when_revision_budget_exhausted_even_if_dirty():
    state = {"citation_issues": ["sorun"], "revision_count": settings.max_report_revisions}
    assert _after_citation_guard(state) == "proceed"
