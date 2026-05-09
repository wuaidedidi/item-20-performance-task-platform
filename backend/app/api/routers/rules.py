from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.response import api_response
from app.models import PerformanceRule, User
from app.schemas.rule import RuleCreateRequest, RuleOut, RuleUpdateRequest
from app.utils.errors import BusinessError
from app.utils.serializers import dump_schema, dump_schema_list

router = APIRouter(prefix="/rules", tags=["绩效规则"])


@router.get("")
def list_rules(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    rules = db.execute(select(PerformanceRule).order_by(PerformanceRule.id.desc())).scalars().all()
    return api_response("获取成功", dump_schema_list(RuleOut, rules))


@router.post("")
def create_rule(payload: RuleCreateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in {"admin", "leader"}:
        raise BusinessError("当前账号没有权限创建规则")
    rule = PerformanceRule(
        rule_name=payload.rule_name,
        rule_type=payload.rule_type,
        base_score=payload.base_score,
        delay_penalty=payload.delay_penalty,
        rejection_penalty=payload.rejection_penalty,
        bonus_per_day=payload.bonus_per_day,
        enabled=payload.enabled,
        description=payload.description,
        created_by=current_user.id,
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return api_response("规则已创建", dump_schema(RuleOut, rule))


@router.put("/{rule_id}")
def update_rule(
    rule_id: int,
    payload: RuleUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in {"admin", "leader"}:
        raise BusinessError("当前账号没有权限修改规则")
    rule = db.get(PerformanceRule, rule_id)
    if not rule:
        raise BusinessError("规则不存在")
    rule.rule_name = payload.rule_name
    rule.rule_type = payload.rule_type
    rule.base_score = payload.base_score
    rule.delay_penalty = payload.delay_penalty
    rule.rejection_penalty = payload.rejection_penalty
    rule.bonus_per_day = payload.bonus_per_day
    rule.enabled = payload.enabled
    rule.description = payload.description
    db.commit()
    db.refresh(rule)
    return api_response("规则已更新", dump_schema(RuleOut, rule))


@router.delete("/{rule_id}")
def delete_rule(rule_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in {"admin", "leader"}:
        raise BusinessError("当前账号没有权限删除规则")
    rule = db.get(PerformanceRule, rule_id)
    if not rule:
        raise BusinessError("规则不存在")
    if rule.score_records:
        raise BusinessError("该规则有关联评分记录，无法删除")
    db.delete(rule)
    db.commit()
    return api_response("规则已删除")
