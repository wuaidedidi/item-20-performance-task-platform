from pydantic import BaseModel, EmailStr, Field

from app.schemas.common import ORMModel


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    display_name: str = Field(min_length=2, max_length=64)
    password: str = Field(min_length=6, max_length=64)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=32)


class LoginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    password: str = Field(min_length=6, max_length=64)


class TokenResponse(ORMModel):
    access_token: str
    token_type: str = "bearer"


class MeResponse(ORMModel):
    id: int
    username: str
    display_name: str
    email: str | None
    phone: str | None
    role: str
    status: str


class PasswordUpdateRequest(BaseModel):
    old_password: str = Field(min_length=6, max_length=64)
    new_password: str = Field(min_length=6, max_length=64)
