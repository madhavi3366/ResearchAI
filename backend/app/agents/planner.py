from __future__ import annotations

import re
from typing import Any

from app.services.llm_service import generate_structured_plan


def clean_query(query: str) -> str:
    return re.sub(r"\s+", " ", query).strip()


async def build_research_plan(query: str) -> dict[str, Any]:
    cleaned = clean_query(query)
    if not cleaned:
        raise ValueError("Research query cannot be empty")

    llm_plan = await generate_structured_plan(cleaned)
    if llm_plan:
        return {
            "research_objective": llm_plan["research_objective"],
            "main_research_question": llm_plan["main_research_question"],
            "sub_questions": llm_plan["sub_questions"][:6],
            "search_strategy": llm_plan["search_strategy"],
            "expected_evidence": llm_plan["expected_evidence"],
        }

    objective = f"Investigate the topic: {cleaned}. Focus on causes, evidence, trade-offs, and practical implications."
    sub_questions = [
        f"What is the core background or definition of {cleaned}?",
        f"What major developments or trends are shaping {cleaned}?",
        f"What evidence, metrics, or case examples support claims about {cleaned}?",
        f"What are the main challenges, trade-offs, or counterarguments related to {cleaned}?",
        f"What are the practical implications or recommendations associated with {cleaned}?",
    ]

    return {
        "research_objective": objective,
        "main_research_question": cleaned,
        "sub_questions": sub_questions,
        "search_strategy": "Use focused queries for definitions, trends, evidence, counterarguments, and implications.",
        "expected_evidence": [
            "authoritative definitions",
            "recent trends or developments",
            "statistics and case examples",
            "supporting and contradictory sources",
        ],
    }
