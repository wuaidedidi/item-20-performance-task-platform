from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models import PerformanceRule, ProjectBoard, ScoreRecord, Task


def get_dashboard_summary(db: Session) -> dict:
    today = date.today()
    start_of_week = today - timedelta(days=6)
    today_completed = db.scalar(
        select(func.count(Task.id)).where(Task.status == "approved", func.date(Task.completed_at) == today)
    ) or 0
    pending_review = db.scalar(select(func.count(Task.id)).where(Task.status == "pending_review")) or 0
    overdue_tasks = db.scalar(
        select(func.count(Task.id)).where(
            Task.due_date.is_not(None),
            Task.status.in_(["draft", "in_progress", "pending_review", "delayed"]),
            Task.due_date < today,
        )
    ) or 0
    completion_rate = db.scalar(
        select(
            func.coalesce(
                (func.sum(case((Task.status == "approved", 1), else_=0)) / func.count(Task.id)) * 100,
                0,
            )
        )
    ) or 0
    avg_score = db.scalar(select(func.coalesce(func.avg(ScoreRecord.score_value), 0))) or 0

    task_status_breakdown = [
        {"name": "草稿", "value": db.scalar(select(func.count(Task.id)).where(Task.status == "draft")) or 0},
        {"name": "进行中", "value": db.scalar(select(func.count(Task.id)).where(Task.status == "in_progress")) or 0},
        {"name": "待审核", "value": db.scalar(select(func.count(Task.id)).where(Task.status == "pending_review")) or 0},
        {"name": "已通过", "value": db.scalar(select(func.count(Task.id)).where(Task.status == "approved")) or 0},
        {"name": "已驳回", "value": db.scalar(select(func.count(Task.id)).where(Task.status == "rejected")) or 0},
        {"name": "延期", "value": db.scalar(select(func.count(Task.id)).where(Task.status == "delayed")) or 0},
    ]

    trend_rows = db.execute(
        select(func.date(ScoreRecord.created_at).label("day"), func.coalesce(func.sum(ScoreRecord.score_value), 0).label("score"))
        .where(ScoreRecord.created_at >= datetime.combine(start_of_week, datetime.min.time(), tzinfo=timezone.utc))
        .group_by("day")
        .order_by("day")
    ).all()
    score_trend = [{"date": str(row.day), "score": float(row.score or 0)} for row in trend_rows]

    board_cards = []
    boards = db.execute(select(ProjectBoard).order_by(ProjectBoard.order_index.asc())).scalars().all()
    for board in boards:
        count = db.scalar(select(func.count(Task.id)).where(Task.board_id == board.id)) or 0
        board_cards.append({"board_name": board.board_name, "task_count": count, "board_type": board.board_type})

    return {
        "today_completed": today_completed,
        "pending_review": pending_review,
        "avg_score": round(float(avg_score), 2),
        "overdue_tasks": overdue_tasks,
        "completion_rate": round(float(completion_rate), 2),
        "task_status_breakdown": task_status_breakdown,
        "score_trend": score_trend,
        "board_cards": board_cards,
    }


def get_board_overview(db: Session) -> list[dict]:
    rows = db.execute(select(Task.status, func.count(Task.id)).group_by(Task.status)).all()
    counter = {status: total for status, total in rows}
    ordered = ["draft", "in_progress", "pending_review", "approved", "rejected", "delayed"]
    return [{"status": item, "count": int(counter.get(item, 0))} for item in ordered]
