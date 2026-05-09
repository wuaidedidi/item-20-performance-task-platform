from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class ReviewLogOut(ORMModel):
    id: int
    task_id: int
    reviewer_id: int
    action: str
    reason: str | None
    created_at: str
    reviewer_name: str | None = None


class ReviewActionRequest(BaseModel):
    action: str = Field(pattern="^(approve|reject)$")
    reason: str | None = None
