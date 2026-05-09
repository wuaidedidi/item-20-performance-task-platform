from __future__ import annotations

import json
import logging
from datetime import date, datetime, timedelta

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.core.security import create_password_hash, verify_password
from app.models import (
    Comment,
    CycleReport,
    PerformanceRule,
    ProjectBoard,
    ReviewLog,
    ScoreRecord,
    TargetItem,
    Task,
    User,
)

logger = logging.getLogger(__name__)


def init_schema_and_seed(db: Session, base_metadata) -> None:
    base_metadata.create_all(bind=db.get_bind())
    ensure_seed_data(db)


def ensure_seed_data(db: Session) -> None:
    admin = db.scalar(select(User).where(User.username == "admin"))
    admin_hash = create_password_hash("123456")
    if not admin:
        admin = User(
            username="admin",
            display_name="系统管理员",
            password_hash=admin_hash,
            role="admin",
            status="active",
            email="admin@example.com",
            phone="13800000000",
        )
        db.add(admin)
        db.flush()
    else:
        admin.display_name = admin.display_name or "系统管理员"
        admin.role = "admin"
        admin.status = "active"
        admin.password_hash = admin_hash
        admin.email = admin.email or "admin@example.com"
        admin.phone = admin.phone or "13800000000"

    demo_users = [
        ("leader", "团队主管", "leader"),
        ("reviewer", "审核人员", "reviewer"),
        ("member", "执行成员", "member"),
    ]
    users: dict[str, User] = {"admin": admin}
    for username, display_name, role in demo_users:
        user = db.scalar(select(User).where(User.username == username))
        if not user:
            user = User(
                username=username,
                display_name=display_name,
                password_hash=create_password_hash("123456"),
                role=role,
                status="active",
                email=f"{username}@example.com",
                phone=None,
            )
            db.add(user)
            db.flush()
        else:
            user.display_name = display_name
            user.role = role
            user.status = "active"
            if not verify_password("123456", user.password_hash):
                user.password_hash = create_password_hash("123456")
        users[username] = user

    board = db.scalar(select(ProjectBoard).where(ProjectBoard.board_name == "核心协作看板"))
    if not board:
        board = ProjectBoard(
            board_name="核心协作看板",
            board_type="delivery",
            description="用于承载团队任务、审核和绩效流转",
            order_index=1,
            created_by=admin.id,
        )
        db.add(board)

    rule = db.scalar(select(PerformanceRule).where(PerformanceRule.rule_name == "标准绩效规则"))
    if not rule:
        rule = PerformanceRule(
            rule_name="标准绩效规则",
            rule_type="base",
            base_score=12,
            delay_penalty=4,
            rejection_penalty=6,
            bonus_per_day=1.5,
            enabled=True,
            description="按时完成获得基础绩效分，延期和驳回触发扣分。",
            created_by=admin.id,
        )
        db.add(rule)

    db.flush()
    member = users["member"]
    reviewer = users["reviewer"]
    leader = users["leader"]
    sample_task = db.scalar(select(Task).where(Task.title == "搭建绩效积分任务流转"))
    if not sample_task:
        sample_task = Task(
            title="搭建绩效积分任务流转",
            description="完成任务创建、分解、执行、审核、评分的闭环流转。",
            priority="high",
            status="in_progress",
            review_status="pending",
            creator_id=leader.id,
            assignee_id=member.id,
            reviewer_id=reviewer.id,
            board_id=board.id,
            due_date=date.today() + timedelta(days=3),
            estimated_points=18,
            actual_points=0,
        )
        db.add(sample_task)
        db.flush()
        db.add_all(
            [
                TargetItem(
                    task_id=sample_task.id,
                    target_name="完成任务表单与列表联动",
                    target_weight=40,
                    progress_percent=70,
                    owner_id=member.id,
                    notes="优先保障流程闭环。",
                ),
                TargetItem(
                    task_id=sample_task.id,
                    target_name="完善审核与评分逻辑",
                    target_weight=60,
                    progress_percent=50,
                    owner_id=reviewer.id,
                    notes="确保驳回原因回写任务。",
                ),
                Comment(
                    task_id=sample_task.id,
                    user_id=leader.id,
                    content="请优先把审批路径和绩效分联动跑通。",
                ),
                ReviewLog(
                    task_id=sample_task.id,
                    reviewer_id=reviewer.id,
                    action="pending",
                    reason="等待成员提交复核。",
                ),
                ScoreRecord(
                    task_id=sample_task.id,
                    user_id=member.id,
                    rule_id=rule.id,
                    score_value=6,
                    score_type="seed_bonus",
                    reason="示例绩效分，用于首次进入页面即有数据展示。",
                ),
            ]
        )

    if not db.scalar(select(CycleReport).where(CycleReport.cycle_name == "本周绩效概览")):
        report_payload = {
            "focus": "任务闭环与绩效分联动",
            "owner": "团队主管",
            "notes": ["任务创建", "目标分解", "审核流转", "绩效统计"],
        }
        db.add(
            CycleReport(
                cycle_name="本周绩效概览",
                start_date=date.today() - timedelta(days=6),
                end_date=date.today(),
                summary_json=json.dumps(report_payload, ensure_ascii=False),
                total_tasks=1,
                completed_tasks=0,
                overdue_tasks=0,
                avg_score=6,
                created_by=admin.id,
            )
        )

    db.commit()
    logger.info("Seed data ensured successfully.")
