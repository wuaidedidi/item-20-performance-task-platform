from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class RuleBase(BaseModel):
    rule_name: str = Field(min_length=2, max_length=100)
    rule_type: str = Field(min_length=2, max_length=32)
    base_score: float = 0.0
    delay_penalty: float = 0.0
    rejection_penalty: float = 0.0
    bonus_per_day: float = 0.0
    enabled: bool = True
    description: str | None = None


class RuleCreateRequest(RuleBase):
    pass


class RuleUpdateRequest(RuleBase):
    pass


class RuleOut(ORMModel):
    id: int
    rule_name: str
    rule_type: str
    base_score: float
    delay_penalty: float
    rejection_penalty: float
    bonus_per_day: float
    enabled: bool
    description: str | None
