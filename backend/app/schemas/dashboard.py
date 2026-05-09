from pydantic import BaseModel


class DashboardSummary(BaseModel):
    today_completed: int
    pending_review: int
    avg_score: float
    overdue_tasks: int
    completion_rate: float
    task_status_breakdown: list[dict]
    score_trend: list[dict]
    board_cards: list[dict]
