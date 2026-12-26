from __future__ import annotations

from typing import Any

import httpx

from app.config import settings


def _search_demo(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    normalized_query = query.lower().replace(" ", "-")
    seed = [
        {
            "title": f"Overview of {query}",
            "url": f"https://example.com/{normalized_query}-overview",
            "content": f"This overview discusses the main themes of {query}, including broad industry impact, adoption patterns, and strategic implications.",
            "published_date": "2025-01-15",
            "source": "example.com",
        },
        {
            "title": f"Industry perspective on {query}",
            "url": f"https://example.com/{normalized_query}-industry",
            "content": f"A sector analysis of {query} highlights market shifts, evidence quality considerations, and operational trade-offs for teams and decision makers.",
            "published_date": "2025-02-02",
            "source": "example.com",
        },
        {
            "title": f"Evidence and reporting on {query}",
            "url": f"https://example.com/{normalized_query}-evidence",
            "content": f"The report reviews signal quality and common limitations when evaluating {query}, with attention to conflicting claims and verification standards.",
            "published_date": "2025-03-04",
            "source": "example.com",
        },
    ]
    return seed[:max_results]


async def search_web(query: str, max_results: int = 5) -> list[dict[str, Any]]:
    if settings.researchai_demo_mode or not settings.tavily_api_key:
        return _search_demo(query, max_results=max_results)

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://api.tavily.com/search",
                json={
                    "api_key": settings.tavily_api_key,
                    "query": query,
                    "max_results": max_results,
                    "include_raw_content": True,
                    "search_depth": "advanced",
                },
            )
            response.raise_for_status()
            payload = response.json()
            results = payload.get("results", [])
            normalized = []
            for item in results:
                source_name = ""
                if item.get("url"):
                    source_name = item["url"].split("/")[2]
                normalized.append(
                    {
                        "title": item.get("title", "Untitled"),
                        "url": item.get("url", ""),
                        "content": item.get("content") or item.get("snippet") or "",
                        "published_date": item.get("published_date"),
                        "source": item.get("source") or source_name,
                    }
                )
            return normalized
    except Exception:
        return _search_demo(query, max_results=max_results)
