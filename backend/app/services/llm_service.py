from __future__ import annotations

import json
from typing import Any

from openai import OpenAI

from app.config import settings


async def generate_structured_plan(query: str) -> dict[str, Any] | None:
    if not settings.openai_api_key or settings.researchai_demo_mode:
        return None

    try:
        client = OpenAI(api_key=settings.openai_api_key)
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a research planner. Return valid JSON with keys: "
                        "research_objective, main_research_question, sub_questions, "
                        "search_strategy, expected_evidence."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Create a research plan for: {query}. "
                        "Provide 3-6 sub-questions and a concise search strategy."
                    ),
                },
            ],
            temperature=0.4,
            response_format={"type": "json_object"},
        )
        payload = response.choices[0].message.content
        if not payload:
            return None
        data = json.loads(payload)
        return {
            "research_objective": data.get("research_objective") or f"Investigate: {query}",
            "main_research_question": data.get("main_research_question") or query,
            "sub_questions": data.get("sub_questions") or [],
            "search_strategy": data.get("search_strategy") or "Use focused searches for definitions, evidence, and implications.",
            "expected_evidence": data.get("expected_evidence") or ["supporting evidence", "counterarguments", "key statistics"],
        }
    except Exception:
        return None
