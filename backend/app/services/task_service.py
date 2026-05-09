from __future__ import annotations

import math
from datetime import date, datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models import Comment, PerformanceRule, ProjectBoard, ReviewLog, ScoreRecord, TargetItem, Task, User
from app.schemas.task import TaskCreateRequest, TaskUpdateRequest
from app.schemas.target import TargetCreateRequest, TargetUpdateRequest
from app.utils.errors import BusinessError


def _resolve_task_view(db: Session, task: Task) -> dict:
    target_count = db.scalar(select(func.count(TargetItem.id)).where(TargetItem.task_id == task.id)) or 0
    comment_count = db.scalar(select(func.count(Comment.id)).where(Comment.task_id == task.id)) or 0
    score_total = db.scalar(select(func.coalesce(func.sum(ScoreRecord.score_value), 0)).where(ScoreRecord.task_id == task.id)) or 0
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "priority": task.priority,
        "status": task.status,
        "review_status": task.review_status,
        "creator_id": task.creator_id,
        "assignee_id": task.assignee_id,
        "reviewer_id": task.reviewer_id,
        "board_id": task.board_id,
        "due_date": task.due_date,
        "completed_at": task.completed_at,
        "estimated_points": task.estimated_points,
        "actual_points": task.actual_points,
        "delay_reason": task.delay_reason,
        "rejection_reason": task.rejection_reason,
        "creator_name": task.creator.display_name if task.creator else None,
        "assignee_name": task.assignee.display_name if task.assignee else None,
        "reviewer_name": task.reviewer.display_name if task.reviewer else None,
        "board_name": task.board.board_name if task.board else None,
        "target_count": target_count,
        "comment_count": comment_count,
        "score_total": float(score_total),
    }


def list_tasks(
    db: Session,
    current_user: User,
    status: str | None = None,
    keyword: str | None = None,
    page: int = 1,
    page_size: int = 10,
) -> dict:
    query = select(Task).options(joinedload(Task.creator), joinedload(Task.assignee), joinedload(Task.reviewer), joinedload(Task.board))
    if current_user.role == "member":
        query = query.where(Task.assignee_id == current_user.id)
    elif current_user.role == "reviewer":
        query = query.where((Task.reviewer_id == current_user.id) | (Task.status == "pending_review"))
    if status:
        query = query.where(Task.status == status)
    if keyword:
        query = query.where(Task.title.contains(keyword) | Task.description.contains(keyword))
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    rows = db.execute(query.order_by(Task.updated_at.desc()).offset((page - 1) * page_size).limit(page_size)).scalars().all()
    return {
        "items": [_resolve_task_view(db, row) for row in rows],
        "total": total,
        "page": page,
        "pageSize": page_size,
    }


def create_task(db: Session, current_user: User, payload: TaskCreateRequest) -> dict:
    if current_user.role not in {"admin", "leader"}:
        raise BusinessError("当前账号没有权限创建任务")
    assignee = db.get(User, payload.assignee_id)
    if not assignee:
        raise BusinessError("执行成员不存在")
    reviewer = db.get(User, payload.reviewer_id) if payload.reviewer_id else None
    board = db.get(ProjectBoard, payload.board_id) if payload.board_id else None
    task = Task(
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        status="draft",
        review_status="pending",
        creator_id=current_user.id,
        assignee_id=payload.assignee_id,
        reviewer_id=payload.reviewer_id,
        board_id=payload.board_id,
        due_date=payload.due_date,
        estimated_points=payload.estimated_points,
        actual_points=0,
    )
    db.add(task)
    db.flush()
    for item in payload.target_items:
        db.add(
            TargetItem(
                task_id=task.id,
                target_name=item.target_name,
                target_weight=item.target_weight,
                progress_percent=item.progress_percent,
                owner_id=item.owner_id or payload.assignee_id,
                notes=item.notes,
            )
        )
    db.add(
        ReviewLog(
            task_id=task.id,
            reviewer_id=payload.reviewer_id or current_user.id,
            action="created",
            reason="任务已创建并进入待执行状态。",
        )
    )
    db.commit()
    db.refresh(task)
    return _resolve_task_view(db, task)


def update_task(db: Session, current_user: User, task_id: int, payload: TaskUpdateRequest) -> dict:
    task = db.get(Task, task_id)
    if not task:
        raise BusinessError("任务不存在")
    if current_user.role not in {"admin", "leader"} and task.creator_id != current_user.id:
        raise BusinessError("当前账号没有权限编辑该任务")
    task.title = payload.title
    task.description = payload.description
    task.priority = payload.priority
    task.assignee_id = payload.assignee_id
    task.reviewer_id = payload.reviewer_id
    task.board_id = payload.board_id
    task.due_date = payload.due_date
    task.estimated_points = payload.estimated_points
    if payload.status:
        task.status = payload.status
    if payload.review_status:
        task.review_status = payload.review_status
    if payload.delay_reason is not None:
        task.delay_reason = payload.delay_reason
    if payload.rejection_reason is not None:
        task.rejection_reason = payload.rejection_reason
    if payload.actual_points is not None:
        task.actual_points = payload.actual_points
    db.commit()
    db.refresh(task)
    return _resolve_task_view(db, task)


def submit_task(db: Session, current_user: User, task_id: int, completion_note: str | None = None) -> dict:
    task = db.get(Task, task_id)
    if not task:
        raise BusinessError("任务不存在")
    if current_user.role == "member" and task.assignee_id != current_user.id:
        raise BusinessError("只能提交本人负责的任务")
    if task.status not in {"in_progress", "draft", "rejected", "delayed"}:
        raise BusinessError("当前任务状态不允许提交")
    task.status = "pending_review"
    task.review_status = "pending"
    task.completed_at = datetime.now(timezone.utc)
    if completion_note:
        task.delay_reason = task.delay_reason or completion_note
    db.add(
        ReviewLog(
            task_id=task.id,
            reviewer_id=current_user.id,
            action="submit",
            reason=completion_note or "成员已提交待审核。",
        )
    )
    db.commit()
    db.refresh(task)
    return _resolve_task_view(db, task)


def review_task(db: Session, current_user: User, task_id: int, action: str, reason: str | None) -> dict:
    task = db.get(Task, task_id)
    if not task:
        raise BusinessError("任务不存在")
    if current_user.role not in {"admin", "reviewer", "leader"}:
        raise BusinessError("当前账号没有权限审核任务")
    if action == "approve":
        task.status = "approved"
        task.review_status = "approved"
        task.completed_at = datetime.now(timezone.utc)
        task.rejection_reason = None
        task.delay_reason = task.delay_reason
        rule = db.scalar(select(PerformanceRule).where(PerformanceRule.enabled.is_(True)).order_by(PerformanceRule.id.asc()))
        base_score = rule.base_score if rule else 10.0
        bonus = 0.0
        if task.due_date and task.completed_at and task.completed_at.date() <= task.due_date:
            bonus = max(0.0, (task.due_date - task.completed_at.date()).days) * (rule.bonus_per_day if rule else 0.0)
        delay_penalty = 0.0
        if task.due_date and task.completed_at and task.completed_at.date() > task.due_date:
            delay_penalty = (rule.delay_penalty if rule else 0.0) + (task.completed_at.date() - task.due_date).days * 1.0
            task.delay_reason = task.delay_reason or "任务已延期完成。"
        final_score = round(max(0.0, base_score + bonus - delay_penalty), 2)
        task.actual_points = final_score
        db.add(
            ScoreRecord(
                task_id=task.id,
                user_id=task.assignee_id,
                rule_id=rule.id if rule else None,
                score_value=final_score,
                score_type="approve",
                reason="任务审核通过并结算绩效分。",
            )
        )
    else:
        task.status = "rejected"
        task.review_status = "rejected"
        task.rejection_reason = reason or "审核未通过"
        task.delay_reason = task.delay_reason or None
        rule = db.scalar(select(PerformanceRule).where(PerformanceRule.enabled.is_(True)).order_by(PerformanceRule.id.asc()))
        penalty = -(rule.rejection_penalty if rule else 5.0)
        task.actual_points = penalty
        db.add(
            ScoreRecord(
                task_id=task.id,
                user_id=task.assignee_id,
                rule_id=rule.id if rule else None,
                score_value=penalty,
                score_type="reject",
                reason=task.rejection_reason,
            )
        )
    db.add(
        ReviewLog(
            task_id=task.id,
            reviewer_id=current_user.id,
            action=action,
            reason=reason,
        )
    )
    db.commit()
    db.refresh(task)
    return _resolve_task_view(db, task)


def mark_delay(db: Session, current_user: User, task_id: int, reason: str) -> dict:
    task = db.get(Task, task_id)
    if not task:
        raise BusinessError("任务不存在")
    if current_user.role not in {"admin", "leader"}:
        raise BusinessError("当前账号没有权限标记延期")
    task.status = "delayed"
    task.delay_reason = reason
    db.add(
        ScoreRecord(
            task_id=task.id,
            user_id=task.assignee_id,
            score_type="delay",
            score_value=-2.0,
            reason=reason,
        )
    )
    db.add(
        ReviewLog(
            task_id=task.id,
            reviewer_id=current_user.id,
            action="delay",
            reason=reason,
        )
    )
    db.commit()
    db.refresh(task)
    return _resolve_task_view(db, task)


def list_targets(db: Session, task_id: int) -> list[TargetItem]:
    return db.execute(select(TargetItem).where(TargetItem.task_id == task_id).order_by(TargetItem.id.asc())).scalars().all()


def create_target(db: Session, current_user: User, payload: TargetCreateRequest) -> TargetItem:
    task = db.get(Task, payload.task_id)
    if not task:
        raise BusinessError("任务不存在")
    if current_user.role not in {"admin", "leader"} and task.creator_id != current_user.id:
        raise BusinessError("当前账号没有权限拆分目标")
    target = TargetItem(
        task_id=payload.task_id,
        target_name=payload.target_name,
        target_weight=payload.target_weight,
        progress_percent=payload.progress_percent,
        owner_id=payload.owner_id,
        notes=payload.notes,
    )
    db.add(target)
    db.commit()
    db.refresh(target)
    return target


def update_target(db: Session, current_user: User, target_id: int, payload: TargetUpdateRequest) -> TargetItem:
    target = db.get(TargetItem, target_id)
    if not target:
        raise BusinessError("目标不存在")
    task = db.get(Task, target.task_id)
    if current_user.role not in {"admin", "leader"} and task.creator_id != current_user.id:
        raise BusinessError("当前账号没有权限修改目标")
    target.target_name = payload.target_name
    target.target_weight = payload.target_weight
    target.progress_percent = payload.progress_percent
    target.owner_id = payload.owner_id
    target.notes = payload.notes
    db.commit()
    db.refresh(target)
    return target


def delete_target(db: Session, current_user: User, target_id: int) -> None:
    target = db.get(TargetItem, target_id)
    if not target:
        raise BusinessError("目标不存在")
    task = db.get(Task, target.task_id)
    if current_user.role not in {"admin", "leader"} and task.creator_id != current_user.id:
        raise BusinessError("当前账号没有权限删除目标")
    db.delete(target)
    db.commit()


def list_comments(db: Session, task_id: int) -> list[Comment]:
    return db.execute(select(Comment).where(Comment.task_id == task_id).order_by(Comment.created_at.desc())).scalars().all()


def create_comment(db: Session, current_user: User, task_id: int, content: str) -> Comment:
    task = db.get(Task, task_id)
    if not task:
        raise BusinessError("任务不存在")
    comment = Comment(task_id=task_id, user_id=current_user.id, content=content)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def delete_comment(db: Session, current_user: User, comment_id: int) -> None:
    comment = db.get(Comment, comment_id)
    if not comment:
        raise BusinessError("评论不存在")
    if current_user.role not in {"admin", "leader"} and comment.user_id != current_user.id:
        raise BusinessError("当前账号没有权限删除这条评论")
    db.delete(comment)
    db.commit()


def list_review_logs(db: Session, task_id: int) -> list[ReviewLog]:
    return db.execute(select(ReviewLog).where(ReviewLog.task_id == task_id).order_by(ReviewLog.created_at.desc())).scalars().all()


def list_boards(db: Session) -> list[ProjectBoard]:
    return db.execute(select(ProjectBoard).order_by(ProjectBoard.order_index.asc(), ProjectBoard.id.asc())).scalars().all()
