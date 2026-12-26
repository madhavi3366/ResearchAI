from __future__ import annotations

from textwrap import dedent


def generate_report(query: str, research_plan: dict, sources: list[dict], summaries: list[dict], verified_claims: list[dict], conflicting_claims: list[dict]) -> str:
    objective = research_plan.get("research_objective", "Research objective not available.")
    report_title = f"Research Report: {query}"

    bullet_points = "\n".join(
        [
            f"- {item.get('claim', 'Unnamed claim')} [confidence: {item.get('confidence', 'Unknown')}]"
            for item in verified_claims
        ]
    ) or "- No verified claims available."

    conflicts = "\n".join(
        [
            f"- {item.get('claim', 'Unnamed claim')} — {item.get('reason', 'No reason provided.') }"
            for item in conflicting_claims
        ]
    ) or "- No material contradictions were detected in the reviewed sources."

    references = "\n".join(
        [
            f"- [{idx + 1}] {item.get('title', 'Untitled')} — {item.get('url', 'No URL available')}"
            for idx, item in enumerate(sources)
        ]
    ) or "- No references were retrieved."

    content = dedent(
        f"""
        # {report_title}

        ## Executive Summary
        This report examines the research question: {query}. The investigation focused on understanding the subject, evaluating evidence quality, and identifying practical implications. {objective}

        ## Research Objective
        {objective}

        ## Research Methodology
        The research workflow began with a structured plan, followed by targeted source retrieval, summarization of relevant references, fact-checking across evidence, and synthesis of the findings into a final report.

        ## Detailed Findings
        {bullet_points}

        ## Conflicting Evidence
        {conflicts}

        ## References
        {references}

        ## Final Conclusion
        Evidence reviewed in this workflow suggests that the topic requires careful evaluation of source reliability, corroboration, and limitations. The strongest conclusions are those that are supported by multiple sources and remain consistent across the evidence base.
        """
    ).strip()

    return content
