from __future__ import annotations

from typing import Any, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from app.agents.fact_checker import extract_claims, fact_check_claims
from app.agents.planner import build_research_plan
from app.agents.report_generator import generate_report
from app.agents.researcher import research_sub_questions
from app.agents.summarizer import summarize_sources


class ResearchState(TypedDict, total=False):
    research_query: str
    objective: str
    research_plan: dict[str, Any]
    sub_questions: list[str]
    search_results: list[dict[str, Any]]
    source_summaries: list[dict[str, Any]]
    extracted_claims: list[dict[str, Any]]
    verified_claims: list[dict[str, Any]]
    conflicting_claims: list[dict[str, Any]]
    unsupported_claims: list[dict[str, Any]]
    retry_count: int
    status: str
    final_report: str
    human_approved: bool
    approval_status: str


async def planner_node(state: ResearchState) -> ResearchState:
    plan = await build_research_plan(state["research_query"])
    return {
        **state,
        "objective": plan["research_objective"],
        "research_plan": plan,
        "sub_questions": plan["sub_questions"],
        "approval_status": "awaiting_human_approval",
        "status": "planned",
    }


async def approval_gate_node(state: ResearchState) -> ResearchState:
    if state.get("human_approved") is not True:
        return {**state, "approval_status": "rejected", "status": "approval_required"}
    return {**state, "approval_status": "approved", "status": "approved"}


async def research_node(state: ResearchState) -> ResearchState:
    results = await research_sub_questions(state["research_query"], state["sub_questions"], limit=3)
    return {
        **state,
        "search_results": results,
        "status": "researched",
    }


async def summary_node(state: ResearchState) -> ResearchState:
    summaries = summarize_sources(state["search_results"])
    claims = extract_claims(summaries)
    return {
        **state,
        "source_summaries": summaries,
        "extracted_claims": claims,
        "status": "summarized",
    }


async def fact_check_node(state: ResearchState) -> ResearchState:
    fact_check = fact_check_claims(state["extracted_claims"], state["search_results"])
    return {
        **state,
        "verified_claims": fact_check["verified_claims"],
        "conflicting_claims": fact_check["conflicting_claims"],
        "unsupported_claims": fact_check["unsupported_claims"],
        "status": "fact_checked",
    }


async def evidence_decision_node(state: ResearchState) -> ResearchState:
    has_reasonable_evidence = len(state.get("verified_claims", [])) >= 1 or len(state.get("search_results", [])) >= 2
    if has_reasonable_evidence:
        return {**state, "status": "sufficient_evidence"}

    if state.get("retry_count", 0) < 2:
        return {**state, "retry_count": state.get("retry_count", 0) + 1, "status": "retry_research"}

    return {**state, "status": "insufficient_evidence"}


async def report_node(state: ResearchState) -> ResearchState:
    final_report = generate_report(
        state["research_query"],
        state["research_plan"],
        state["search_results"],
        state["source_summaries"],
        state["verified_claims"],
        state["conflicting_claims"],
    )
    return {
        **state,
        "final_report": final_report,
        "status": "completed",
    }


def decide_next_step(state: ResearchState) -> str:
    status = state.get("status")
    if status == "retry_research":
        return "research"
    if status in {"sufficient_evidence", "insufficient_evidence"}:
        return "report"
    return "report"


def build_workflow():
    builder = StateGraph(ResearchState)
    builder.add_node("planner", planner_node)
    builder.add_node("approval_gate", approval_gate_node)
    builder.add_node("research", research_node)
    builder.add_node("summarize", summary_node)
    builder.add_node("fact_check", fact_check_node)
    builder.add_node("evidence_decision", evidence_decision_node)
    builder.add_node("report", report_node)

    builder.add_edge(START, "planner")
    builder.add_edge("planner", "approval_gate")
    builder.add_conditional_edges(
        "approval_gate",
        lambda state: "research" if state.get("human_approved") is True else "end",
        {
            "research": "research",
            "end": END,
        },
    )
    builder.add_edge("research", "summarize")
    builder.add_edge("summarize", "fact_check")
    builder.add_edge("fact_check", "evidence_decision")
    builder.add_conditional_edges(
        "evidence_decision",
        decide_next_step,
        {
            "research": "research",
            "report": "report",
        },
    )
    builder.add_edge("report", END)

    return builder.compile(checkpointer=MemorySaver())


async def execute_research_workflow(query: str, human_approved: bool = True) -> ResearchState:
    workflow = build_workflow()
    initial_state: ResearchState = {
        "research_query": query,
        "retry_count": 0,
        "status": "started",
        "human_approved": human_approved,
    }
    result = await workflow.ainvoke(initial_state, config={"configurable": {"thread_id": "researchai"}})
    return result
