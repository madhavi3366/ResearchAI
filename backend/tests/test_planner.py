import asyncio

from app.agents.planner import build_research_plan


def test_build_research_plan_creates_sub_questions():
    plan = asyncio.run(build_research_plan("How is generative AI shaping software engineering jobs in India?"))

    assert plan["main_research_question"].startswith("How is generative AI shaping software engineering jobs in India?")
    assert isinstance(plan["sub_questions"], list)
    assert len(plan["sub_questions"]) >= 3
    assert "research_objective" in plan
