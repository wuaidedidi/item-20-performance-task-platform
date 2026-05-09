from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class CommentCreateRequest(BaseModel):
    task_id: int
    content: str = Field(min_length=1, max_length=1000)


class CommentOut(ORMModel):
    id: int
    task_id: int
    user_id: int
    content: str
    created_at: str
    user_name: str | None = None
