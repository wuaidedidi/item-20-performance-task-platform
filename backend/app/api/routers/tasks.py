from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.response import api_response
from app.models import Comment, ReviewLog, ScoreRecord, TargetItem, Task, User
from app.schemas.comment import CommentCreateRequest, CommentOut
from app.schemas.review import ReviewActionRequest, ReviewLogOut
from app.schemas.score import ScoreOut
from app.schemas.target import TargetCreateRequest, TargetOut, TargetUpdateRequest
from app.schemas.task import TaskCreateRequest, TaskDelayRequest, TaskOut, TaskReviewRequest, TaskSubmitRequest, TaskUpdateRequest
from app.services.task_service import (
    create_comment,
    create_target,
    create_task,
    delete_comment,
    delete_target,
    list_comments,
    list_review_logs,
    list_tasks,
    list_targets,
    mark_delay,
    review_task,
    submit_task,
    update_target,
    update_task,
)
from app.utils.errors import BusinessError
from app.utils.serializers import dump_schema, dump_schema_list

router = APIRouter(prefix="/tasks", tags=["任务管理"])


@router.get("")
def get_tasks(
    status: str | None = Query(default=None),
    keyword: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return api_response("获取成功", list_tasks(db, current_user, status, keyword, page, page_size))


@router.post("")
def post_task(
    payload: TaskCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return api_response("任务已创建", create_task(db, current_user, payload))


@router.put("/{task_id}")
def put_task(
    task_id: int,
    payload: TaskUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return api_response("任务已更新", update_task(db, current_user, task_id, payload))


@router.post("/{task_id}/submit")
def submit(
    task_id: int,
    payload: TaskSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return api_response("任务已提交审核", submit_task(db, current_user, task_id, payload.completion_note))


@router.post("/{task_id}/review")
def review(
    task_id: int,
    payload: TaskReviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return api_response("审核已完成", review_task(db, current_user, task_id, payload.action, payload.reason))


@router.post("/{task_id}/delay")
def delay(
    task_id: int,
    payload: TaskDelayRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return api_response("延期已记录", mark_delay(db, current_user, task_id, payload.reason))


@router.get("/{task_id}/targets")
def get_task_targets(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return api_response("获取成功", dump_schema_list(TargetOut, list_targets(db, task_id)))


@router.post("/targets")
def add_target(payload: TargetCreateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    target = create_target(db, current_user, payload)
    return api_response("目标已添加", dump_schema(TargetOut, target))


@router.put("/targets/{target_id}")
def edit_target(target_id: int, payload: TargetUpdateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    target = update_target(db, current_user, target_id, payload)
    return api_response("目标已更新", dump_schema(TargetOut, target))


@router.delete("/targets/{target_id}")
def remove_target(target_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    delete_target(db, current_user, target_id)
    return api_response("目标已删除")


@router.get("/{task_id}/comments")
def get_task_comments(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    comments = list_comments(db, task_id)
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


@router.post("/{task_id}/comments")
def add_task_comment(task_id: int, payload: CommentCreateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if payload.task_id != task_id:
        raise BusinessError("任务编号不一致")
    comment = create_comment(db, current_user, task_id, payload.content)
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


@router.delete("/comments/{comment_id}")
def remove_task_comment(comment_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    delete_comment(db, current_user, comment_id)
    return api_response("评论已删除")


@router.get("/{task_id}/reviews")
def get_task_reviews(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    logs = list_review_logs(db, task_id)
    rows = []
    for log in logs:
        rows.append(
            {
                "id": log.id,
                "task_id": log.task_id,
                "reviewer_id": log.reviewer_id,
                "action": log.action,
                "reason": log.reason,
                "created_at": log.created_at.isoformat(),
                "reviewer_name": log.task.reviewer.display_name if log.task and log.task.reviewer else None,
            }
        )
    return api_response("获取成功", rows)
