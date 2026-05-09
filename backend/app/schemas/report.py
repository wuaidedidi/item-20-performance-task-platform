from datetime import date

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class ReportCreateRequest(BaseModel):
    cycle_name: str = Field(min_length=2, max_length=100)
    start_date: date
    end_date: date


class ReportOut(ORMModel):
    id: int
    cycle_name: str
    start_date: date
    end_date: date
    summary_json: str
    total_tasks: int
    completed_tasks: int
    overdue_tasks: int
    avg_score: float
    created_by: int | None
    created_at: str
