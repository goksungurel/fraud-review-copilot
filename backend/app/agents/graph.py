from __future__ import annotations

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph

try:
    import psycopg
    from langgraph.checkpoint.postgres import PostgresSaver
except ImportError:  # psycopg kurulu degilse MemorySaver'a dusulur
    psycopg = None
    PostgresSaver = None

from app.agents.nodes.citation_guard import citation_guard
from app.agents.nodes.context_gatherer import context_gatherer
from app.agents.nodes.decision import decision
from app.agents.nodes.human_review import human_review
from app.agents.nodes.investigator import investigator
from app.agents.nodes.report_writer import report_writer
from app.agents.state import CaseState
from app.core.config import settings


def _after_citation_guard(state: CaseState) -> str:
    """citation_guard sonrasi: sorun varsa ve revizyon hakki kaldiysa rapor
    tekrar yazilir; yoksa (temiz ya da revizyon hakki bitti) karara gecilir.

    Revizyon hakki biterse rapor temiz olmasa bile devam ediyoruz, ama
    decision node'una bu durumu rationale'da belirtmesi icin not dusuyoruz --
    boylece sistem sessizce kirli bir raporu "temizmis gibi" sunmuyor.
    """
    if state["citation_issues"] and state["revision_count"] < settings.max_report_revisions:
        return "revise"
    return "proceed"


def _build_checkpointer():
    """DATABASE_URL set edilmisse Postgres'te kalici agent state (gercek
    production davranisi); edilmemisse (ornegin hizli lokal eval kosusu
    icin) RAM'de gecici MemorySaver."""
    if settings.database_url and PostgresSaver is not None:
        conn = psycopg.connect(settings.database_url, autocommit=True)
        saver = PostgresSaver(conn)
        saver.setup()
        return saver
    return MemorySaver()


def build_graph():
    graph = StateGraph(CaseState)

    graph.add_node("context_gatherer", context_gatherer)
    graph.add_node("investigator", investigator)
    graph.add_node("report_writer", report_writer)
    graph.add_node("citation_guard", citation_guard)
    graph.add_node("decision", decision)
    graph.add_node("human_review", human_review)

    graph.set_entry_point("context_gatherer")
    graph.add_edge("context_gatherer", "investigator")
    graph.add_edge("investigator", "report_writer")
    graph.add_edge("report_writer", "citation_guard")
    graph.add_conditional_edges(
        "citation_guard",
        _after_citation_guard,
        {"revise": "report_writer", "proceed": "decision"},
    )
    graph.add_edge("decision", "human_review")
    graph.add_edge("human_review", END)

    return graph.compile(checkpointer=_build_checkpointer(), interrupt_before=["human_review"])
