from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.response import api_response
from app.models import User
from app.schemas.user import UserOut, UserSelectOut
from app.utils.serializers import dump_schema, dump_schema_list

router = APIRouter(prefix="/users", tags=["用户"])


@router.get("/select")
def select_users(
    role: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(User).where(User.status == "active")
    if role:
        query = query.where(User.role == role)
    users = db.execute(query.order_by(User.role.asc(), User.id.asc())).scalars().all()
    return api_response("获取成功", dump_schema_list(UserSelectOut, users))


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return api_response("获取成功", dump_schema(UserOut, current_user))
