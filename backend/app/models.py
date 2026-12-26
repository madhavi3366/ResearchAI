from datetime import datetime, timezone

from sqlalchemy import JSON, Column, Integer, String, Text

from app.database import Base


class ResearchJob(Base):
    __tablename__ = "research_jobs"

    id = Column(Integer, primary_key=True, index=True)
    query = Column(Text, nullable=False)
    objective = Column(Text, default="")
    status = Column(String, default="queued")
    plan = Column(JSON, default=dict)
    sub_questions = Column(JSON, default=list)
    search_results = Column(JSON, default=list)
    source_summaries = Column(JSON, default=list)
    extracted_claims = Column(JSON, default=list)
    final_report = Column(Text, default="")
    created_at = Column(String, default=lambda: datetime.now(timezone.utc).isoformat())
    updated_at = Column(String, default=lambda: datetime.now(timezone.utc).isoformat(), onupdate=lambda: datetime.now(timezone.utc).isoformat())
