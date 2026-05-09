from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class TargetCreateRequest(BaseModel):
    task_id: int
    target_name: str = Field(min_length=2, max_length=150)
    target_weight: float = 0.0
    progress_percent: int = Field(default=0, ge=0, le=100)
    owner_id: int | None = None
    notes: str | None = None


class TargetUpdateRequest(BaseModel):
    target_name: str = Field(min_length=2, max_length=150)
    target_weight: float = 0.0
    progress_percent: int = Field(default=0, ge=0, le=100)
    owner_id: int | None = None
    notes: str | None = None


class TargetOut(ORMModel):
    id: int
    task_id: int
    target_name: str
    target_weight: float
    progress_percent: int
    owner_id: int | None
    notes: str | None
