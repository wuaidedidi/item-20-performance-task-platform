from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.response import api_response
from app.models import CycleReport, User
from app.schemas.report import ReportCreateRequest, ReportOut
from app.services.report_service import create_cycle_report, list_reports
from app.utils.errors import BusinessError
from app.utils.serializers import dump_schema, dump_schema_list

router = APIRouter(prefix="/reports", tags=["周期统计"])


@router.get("")
def get_reports(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    reports = list_reports(db)
    rows = []
    for report in reports:
        rows.append(
            {
                "id": report.id,
                "cycle_name": report.cycle_name,
                "start_date": report.start_date,
                "end_date": report.end_date,
                "summary_json": report.summary_json,
                "total_tasks": report.total_tasks,
                "completed_tasks": report.completed_tasks,
                "overdue_tasks": report.overdue_tasks,
                "avg_score": report.avg_score,
                "created_by": report.created_by,
                "created_at": report.created_at.isoformat(),
            }
        )
    return api_response("获取成功", rows)


@router.post("")
def add_report(
    payload: ReportCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in {"admin", "leader"}:
        raise BusinessError("当前账号没有权限生成周期统计")
    report = create_cycle_report(db, current_user.id, payload.cycle_name, payload.start_date, payload.end_date)
    return api_response(
        "周期统计已生成",
        {
            "id": report.id,
            "cycle_name": report.cycle_name,
            "start_date": report.start_date,
            "end_date": report.end_date,
            "summary_json": report.summary_json,
            "total_tasks": report.total_tasks,
            "completed_tasks": report.completed_tasks,
            "overdue_tasks": report.overdue_tasks,
            "avg_score": report.avg_score,
            "created_by": report.created_by,
            "created_at": report.created_at.isoformat(),
        },
    )
