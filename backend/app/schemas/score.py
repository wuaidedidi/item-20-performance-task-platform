from pydantic import BaseModel

from app.schemas.common import ORMModel


class ScoreOut(ORMModel):
    id: int
    task_id: int | None
    user_id: int
    rule_id: int | None
    score_value: float
    score_type: str
    reason: str | None
    created_at: str
    task_title: str | None = None
    user_name: str | None = None
    rule_name: str | None = None
