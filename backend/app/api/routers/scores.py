from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.response import api_response
from app.models import ScoreRecord, User
from app.schemas.score import ScoreOut
from app.utils.serializers import dump_schema_list

router = APIRouter(prefix="/scores", tags=["评分记录"])


@router.get("")
def list_scores(
    task_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(ScoreRecord).order_by(ScoreRecord.created_at.desc())
    if task_id:
        query = query.where(ScoreRecord.task_id == task_id)
    rows = db.execute(query).scalars().all()
    result = []
    for record in rows:
        result.append(
            {
                "id": record.id,
                "task_id": record.task_id,
                "user_id": record.user_id,
                "rule_id": record.rule_id,
                "score_value": record.score_value,
                "score_type": record.score_type,
                "reason": record.reason,
                "created_at": record.created_at.isoformat(),
                "task_title": record.task.title if record.task else None,
                "user_name": record.user.display_name if record.user else None,
                "rule_name": record.rule.rule_name if record.rule else None,
            }
        )
    return api_response("获取成功", result)
