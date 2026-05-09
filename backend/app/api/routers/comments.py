from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.response import api_response
from app.models import Comment, User
from app.schemas.comment import CommentCreateRequest, CommentOut
from app.services.task_service import create_comment, delete_comment
from app.utils.serializers import dump_schema_list

router = APIRouter(prefix="/comments", tags=["协作评论"])


@router.get("")
def list_all_comments(
    task_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Comment).order_by(Comment.created_at.desc())
    if task_id:
        query = query.where(Comment.task_id == task_id)
    comments = db.execute(query).scalars().all()
    rows = []
    for comment in comments:
        rows.append(
            {
                "id": comment.id,
                "task_id": comment.task_id,
                "user_id": comment.user_id,
                "content": comment.content,
                "created_at": comment.created_at.isoformat(),
                "user_name": comment.user.display_name if comment.user else None,
            }
        )
    return api_response("获取成功", rows)


@router.post("")
def add_comment(
    payload: CommentCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    comment = create_comment(db, current_user, payload.task_id, payload.content)
    return api_response(
        "评论已发布",
        {
            "id": comment.id,
            "task_id": comment.task_id,
            "user_id": comment.user_id,
            "content": comment.content,
            "created_at": comment.created_at.isoformat(),
            "user_name": comment.user.display_name if comment.user else None,
        },
    )


@router.delete("/{comment_id}")
def remove_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    delete_comment(db, current_user, comment_id)
    return api_response("评论已删除")
