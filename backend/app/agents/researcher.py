from __future__ import annotations

from typing import Any

from app.services.tavily_service import search_web


async def research_sub_questions(query: str, sub_questions: list[str], limit: int = 5) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    seen_urls: set[str] = set()

    for sub_question in sub_questions:
        search_results = await search_web(f"{query} {sub_question}", max_results=limit)
        for result in search_results:
            url = result.get("url")
            if not url or url in seen_urls:
                continue
            seen_urls.add(url)
            results.append(
                {
                    "query": sub_question,
                    "title": result.get("title", "Untitled"),
                    "url": url,
                    "domain": result.get("source") or url.split("/")[2],
                    "published_date": result.get("published_date"),
                    "snippet": result.get("content", "")[:500],
                    "content": result.get("content", ""),
                }
            )
    return results
