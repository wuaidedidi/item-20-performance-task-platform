from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.core.response import api_response
from app.models import ProjectBoard, User
from app.schemas.board import BoardCreateRequest, BoardOut, BoardUpdateRequest
from app.services.dashboard_service import get_board_overview
from app.utils.errors import BusinessError
from app.utils.serializers import dump_schema, dump_schema_list

router = APIRouter(prefix="/boards", tags=["看板"])


@router.get("")
def list_boards(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    boards = db.execute(select(ProjectBoard).order_by(ProjectBoard.order_index.asc(), ProjectBoard.id.asc())).scalars().all()
    return api_response("获取成功", dump_schema_list(BoardOut, boards))


@router.get("/overview")
def overview(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return api_response("获取成功", get_board_overview(db))


@router.post("")
def create_board(
    payload: BoardCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in {"admin", "leader"}:
        raise BusinessError("当前账号没有权限创建看板")
    board = ProjectBoard(
        board_name=payload.board_name,
        board_type=payload.board_type,
        description=payload.description,
        order_index=payload.order_index,
        created_by=current_user.id,
    )
    db.add(board)
    db.commit()
    db.refresh(board)
    return api_response("看板已创建", dump_schema(BoardOut, board))


@router.put("/{board_id}")
def update_board(
    board_id: int,
    payload: BoardUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in {"admin", "leader"}:
        raise BusinessError("当前账号没有权限修改看板")
    board = db.get(ProjectBoard, board_id)
    if not board:
        raise BusinessError("看板不存在")
    board.board_name = payload.board_name
    board.board_type = payload.board_type
    board.description = payload.description
    board.order_index = payload.order_index
    db.commit()
    db.refresh(board)
    return api_response("看板已更新", dump_schema(BoardOut, board))


@router.delete("/{board_id}")
def delete_board(
    board_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in {"admin", "leader"}:
        raise BusinessError("当前账号没有权限删除看板")
    board = db.get(ProjectBoard, board_id)
    if not board:
        raise BusinessError("看板不存在")
    if board.tasks:
        raise BusinessError("该看板有关联任务，无法删除")
    db.delete(board)
    db.commit()
    return api_response("看板已删除")
