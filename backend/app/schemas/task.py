from datetime import date, datetime

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class TargetInline(BaseModel):
    target_name: str = Field(min_length=2, max_length=150)
    target_weight: float = 0.0
    progress_percent: int = Field(default=0, ge=0, le=100)
    owner_id: int | None = None
    notes: str | None = None


class TaskBase(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    description: str | None = None
    priority: str = Field(default="medium", max_length=16)
    assignee_id: int
    reviewer_id: int | None = None
    board_id: int | None = None
    due_date: date | None = None
    estimated_points: float = 0.0
    target_items: list[TargetInline] = []


class TaskCreateRequest(TaskBase):
    pass


class TaskUpdateRequest(TaskBase):
    status: str | None = None
    review_status: str | None = None
    delay_reason: str | None = None
    rejection_reason: str | None = None
    actual_points: float | None = None


class TaskSubmitRequest(BaseModel):
    completion_note: str | None = None


class TaskReviewRequest(BaseModel):
    action: str = Field(pattern="^(approve|reject)$")
    reason: str | None = None


class TaskDelayRequest(BaseModel):
    reason: str = Field(min_length=2, max_length=500)


class TaskOut(ORMModel):
    id: int
    title: str
    description: str | None
    priority: str
    status: str
    review_status: str
    creator_id: int
    assignee_id: int
    reviewer_id: int | None
    board_id: int | None
    due_date: date | None
    completed_at: datetime | None
    estimated_points: float
    actual_points: float
    delay_reason: str | None
    rejection_reason: str | None
    creator_name: str | None = None
    assignee_name: str | None = None
    reviewer_name: str | None = None
    board_name: str | None = None
    target_count: int = 0
    comment_count: int = 0
    score_total: float = 0.0
