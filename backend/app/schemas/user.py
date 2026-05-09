from pydantic import BaseModel, EmailStr, Field

from app.schemas.common import ORMModel


class UserOut(ORMModel):
    id: int
    username: str
    display_name: str
    email: str | None
    phone: str | None
    role: str
    status: str


class UserSelectOut(ORMModel):
    id: int
    display_name: str
    role: str
    status: str


class ProfileUpdateRequest(BaseModel):
    display_name: str = Field(min_length=2, max_length=64)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=32)
