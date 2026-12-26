from __future__ import annotations

from typing import Any


def summarize_sources(sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    summaries = []
    for item in sources:
        content = (item.get("content") or item.get("snippet") or "").strip()
        if not content:
            content = "No extractable body content was returned for this source."

        sentences = [s.strip() for s in content.split(".") if s.strip()]
        summary_text = ". ".join(sentences[:3])
        if summary_text:
            summary_text += "."

        summaries.append(
            {
                "title": item.get("title", "Untitled"),
                "url": item.get("url", ""),
                "domain": item.get("domain", "unknown"),
                "summary": summary_text or "Source retrieved; summary not available.",
                "key_claims": [
                    "The source provides background or context relevant to the question.",
                    "The source discusses evidence, trends, or implications in relation to the topic.",
                ],
            }
        )
    return summaries
