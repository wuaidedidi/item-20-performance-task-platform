from __future__ import annotations

import json
from datetime import date, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import CycleReport, ScoreRecord, Task
from app.utils.errors import BusinessError


def list_reports(db: Session) -> list[CycleReport]:
    return db.execute(select(CycleReport).order_by(CycleReport.created_at.desc())).scalars().all()


def create_cycle_report(db: Session, current_user_id: int, cycle_name: str, start_date: date, end_date: date) -> CycleReport:
    if start_date > end_date:
        raise BusinessError("开始日期不能晚于结束日期")
    tasks = db.execute(select(Task).where(Task.created_at >= datetime.combine(start_date, datetime.min.time()), Task.created_at <= datetime.combine(end_date, datetime.max.time()))).scalars().all()
    total_tasks = len(tasks)
    completed_tasks = len([task for task in tasks if task.status == "approved"])
    overdue_tasks = len([task for task in tasks if task.status in {"delayed", "rejected"} or (task.due_date and task.completed_at and task.completed_at.date() > task.due_date)])
    avg_score = db.scalar(
        select(func.coalesce(func.avg(ScoreRecord.score_value), 0)).where(
            ScoreRecord.created_at >= datetime.combine(start_date, datetime.min.time()),
            ScoreRecord.created_at <= datetime.combine(end_date, datetime.max.time()),
        )
    ) or 0
    summary = {
        "cycle_name": cycle_name,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "overdue_tasks": overdue_tasks,
        "avg_score": round(float(avg_score), 2),
        "completion_rate": round((completed_tasks / total_tasks * 100) if total_tasks else 0, 2),
    }
    report = CycleReport(
        cycle_name=cycle_name,
        start_date=start_date,
        end_date=end_date,
        summary_json=json.dumps(summary, ensure_ascii=False),
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        overdue_tasks=overdue_tasks,
        avg_score=float(avg_score),
        created_by=current_user_id,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report
