from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.agents.planner import build_research_plan
from app.config import settings
from app.database import get_db
from app.models import ResearchJob
from app.workflow.graph import execute_research_workflow

router = APIRouter(prefix=settings.api_prefix)


class ResearchPlanRequest(BaseModel):
    query: str


class ResearchRequest(BaseModel):
    query: str
    approved: bool = False


class ResearchJobOut(BaseModel):
    id: int
    query: str
    objective: str
    status: str
    plan: dict[str, Any]
    sub_questions: list[str]
    search_results: list[dict[str, Any]]
    source_summaries: list[dict[str, Any]]
    extracted_claims: list[dict[str, Any]]
    final_report: str


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


@router.get("/jobs")
async def list_jobs(db: Session = Depends(get_db)) -> list[ResearchJobOut]:
    jobs = db.query(ResearchJob).order_by(ResearchJob.id.desc()).all()
    return [
        ResearchJobOut(
            id=job.id,
            query=job.query,
            objective=job.objective or "",
            status=job.status,
            plan=job.plan or {},
            sub_questions=job.sub_questions or [],
            search_results=job.search_results or [],
            source_summaries=job.source_summaries or [],
            extracted_claims=job.extracted_claims or [],
            final_report=job.final_report or "",
        )
        for job in jobs
    ]


@router.get("/jobs/{job_id}")
async def get_job(job_id: int, db: Session = Depends(get_db)) -> ResearchJobOut:
    job = db.query(ResearchJob).filter(ResearchJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return ResearchJobOut(
        id=job.id,
        query=job.query,
        objective=job.objective or "",
        status=job.status,
        plan=job.plan or {},
        sub_questions=job.sub_questions or [],
        search_results=job.search_results or [],
        source_summaries=job.source_summaries or [],
        extracted_claims=job.extracted_claims or [],
        final_report=job.final_report or "",
    )


@router.post("/research/plan")
async def plan_research(request: ResearchPlanRequest) -> dict[str, Any]:
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query is required.")

    plan = await build_research_plan(request.query.strip())
    return {
        "query": request.query.strip(),
        "objective": plan.get("research_objective"),
        "plan": plan,
        "sub_questions": plan.get("sub_questions") or [],
        "status": "approval_required",
    }


@router.post("/research")
async def create_research(request: ResearchRequest, db: Session = Depends(get_db)) -> ResearchJobOut:
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query is required.")
    if not request.approved:
        raise HTTPException(status_code=400, detail="Research plan must be approved before execution.")

    job = ResearchJob(
        query=request.query.strip(),
        status="running",
        objective="",
        plan={},
        sub_questions=[],
        search_results=[],
        source_summaries=[],
        extracted_claims=[],
        final_report="",
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    try:
        state = await execute_research_workflow(request.query.strip(), human_approved=True)
    except Exception as exc:  # pragma: no cover - fail-safe for graceful handling
        job.status = "failed"
        job.objective = "Research workflow failed during execution."
        db.add(job)
        db.commit()
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    job.objective = state.get("objective") or ""
    job.status = state.get("status") or "completed"
    job.plan = state.get("research_plan") or {}
    job.sub_questions = state.get("sub_questions") or []
    job.search_results = state.get("search_results") or []
    job.source_summaries = state.get("source_summaries") or []
    job.extracted_claims = state.get("extracted_claims") or []
    job.final_report = state.get("final_report") or ""
    db.add(job)
    db.commit()
    db.refresh(job)

    return ResearchJobOut(
        id=job.id,
        query=job.query,
        objective=job.objective or "",
        status=job.status,
        plan=job.plan or {},
        sub_questions=job.sub_questions or [],
        search_results=job.search_results or [],
        source_summaries=job.source_summaries or [],
        extracted_claims=job.extracted_claims or [],
        final_report=job.final_report or "",
    )
