from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, create_password_hash, verify_password
from app.models import User
from app.schemas.auth import LoginRequest, RegisterRequest
from app.utils.errors import BusinessError


def register_user(db: Session, payload: RegisterRequest) -> User:
    username_exists = db.scalar(select(User).where(User.username == payload.username))
    if username_exists:
        raise BusinessError("用户名已存在")
    user = User(
        username=payload.username,
        display_name=payload.display_name,
        email=payload.email,
        phone=payload.phone,
        password_hash=create_password_hash(payload.password),
        role="member",
        status="active",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def login_user(db: Session, payload: LoginRequest) -> str:
    user = db.scalar(select(User).where(User.username == payload.username))
    if not user or user.status != "active" or not verify_password(payload.password, user.password_hash):
        raise BusinessError("用户名或密码不正确", code=401)
    return create_access_token(subject=str(user.id), role=user.role)


def update_profile(db: Session, user: User, display_name: str, email: str | None, phone: str | None) -> User:
    user.display_name = display_name
    user.email = email
    user.phone = phone
    db.commit()
    db.refresh(user)
    return user


def update_password(db: Session, user: User, old_password: str, new_password: str) -> None:
    if not verify_password(old_password, user.password_hash):
        raise BusinessError("原密码不正确")
    user.password_hash = create_password_hash(new_password)
    db.commit()
