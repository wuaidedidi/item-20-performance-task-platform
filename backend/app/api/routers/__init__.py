from app.api.routers.auth import router as auth_router
from app.api.routers.boards import router as boards_router
from app.api.routers.comments import router as comments_router
from app.api.routers.dashboard import router as dashboard_router
from app.api.routers.reports import router as reports_router
from app.api.routers.reviews import router as reviews_router
from app.api.routers.rules import router as rules_router
from app.api.routers.scores import router as scores_router
from app.api.routers.tasks import router as tasks_router
from app.api.routers.users import router as users_router

all_routers = [
    auth_router,
    users_router,
    dashboard_router,
    tasks_router,
    rules_router,
    boards_router,
    reviews_router,
    comments_router,
    scores_router,
    reports_router,
]
