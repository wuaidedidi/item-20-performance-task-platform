from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.response import api_response
from app.models import User
from app.schemas.auth import LoginRequest, PasswordUpdateRequest, RegisterRequest, TokenResponse
from app.schemas.user import ProfileUpdateRequest, UserOut
from app.services.auth_service import login_user, register_user, update_password, update_profile
from app.utils.serializers import dump_schema

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    user = register_user(db, payload)
    return api_response("注册成功", dump_schema(UserOut, user))


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    token = login_user(db, payload)
    return api_response("登录成功", dump_schema(TokenResponse, {"access_token": token}))


@router.get("/me")
def me(current_user: User = Depends(get_current_user)):
    return api_response("获取成功", dump_schema(UserOut, current_user))


@router.put("/me")
def update_me(
    payload: ProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user = update_profile(db, current_user, payload.display_name, payload.email, payload.phone)
    return api_response("资料已更新", dump_schema(UserOut, user))


@router.put("/me/password")
def update_me_password(
    payload: PasswordUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    update_password(db, current_user, payload.old_password, payload.new_password)
    return api_response("密码已更新")
