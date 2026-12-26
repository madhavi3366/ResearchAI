import asyncio

from app.workflow.graph import execute_research_workflow


def test_workflow_runs_with_query():
    result = asyncio.run(
        execute_research_workflow("Explain the role of autonomous agents in research workflows.", human_approved=True)
    )

    assert result["research_query"]
    assert "status" in result
    assert "research_plan" in result
