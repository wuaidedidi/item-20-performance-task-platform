from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class BoardBase(BaseModel):
    board_name: str = Field(min_length=2, max_length=100)
    board_type: str = Field(default="default", max_length=32)
    description: str | None = None
    order_index: int = 0


class BoardCreateRequest(BoardBase):
    pass


class BoardUpdateRequest(BoardBase):
    pass


class BoardOut(ORMModel):
    id: int
    board_name: str
    board_type: str
    description: str | None
    order_index: int
