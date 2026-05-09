from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.response import api_response
from app.models import Task, User
from app.schemas.review import ReviewActionRequest
from app.services.task_service import review_task

router = APIRouter(prefix="/reviews", tags=["审核流程"])


@router.get("/pending")
def pending_reviews(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Task).where(Task.status == "pending_review")
    if current_user.role == "reviewer":
        query = query.where(Task.reviewer_id == current_user.id)
    tasks = db.execute(query.order_by(Task.updated_at.desc())).scalars().all()
    rows = []
    for task in tasks:
        rows.append(
            {
                "id": task.id,
                "title": task.title,
                "status": task.status,
                "review_status": task.review_status,
                "assignee_name": task.assignee.display_name if task.assignee else None,
                "reviewer_name": task.reviewer.display_name if task.reviewer else None,
                "due_date": task.due_date.isoformat() if task.due_date else None,
            }
        )
    return api_response("获取成功", rows)


@router.post("/{task_id}")
def review_task_api(
    task_id: int,
    payload: ReviewActionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return api_response("审核已完成", review_task(db, current_user, task_id, payload.action, payload.reason))
