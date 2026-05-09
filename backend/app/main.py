from __future__ import annotations

import logging
from pathlib import Path
import time

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import OperationalError

from app.api.routers import all_routers
from app.core.config import settings
from app.core.logging import setup_logging
from app.core.response import api_response
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models import *  # noqa: F401,F403
from app.services.bootstrap import ensure_seed_data
from app.utils.errors import BusinessError

setup_logging()
logger = logging.getLogger(__name__)
frontend_dist = Path("/app/frontend-dist")

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in all_routers:
    app.include_router(router, prefix=settings.api_prefix)

if frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=frontend_dist / "assets"), name="assets")


@app.on_event("startup")
def on_startup() -> None:
    logger.info("Preparing database...")
    if engine.url.get_backend_name() == "sqlite":
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        try:
            ensure_seed_data(db)
        finally:
            db.close()
        logger.info("SQLite database is ready.")
        return

    logger.info("Waiting for database to become available...")
    last_error = None
    for attempt in range(1, 31):
        try:
            with engine.connect() as connection:
                connection.exec_driver_sql("SELECT 1")
            Base.metadata.create_all(bind=engine)
            with engine.begin() as conn:
                pass
            db = SessionLocal()
            try:
                ensure_seed_data(db)
            finally:
                db.close()
            logger.info("Database is ready.")
            return
        except OperationalError as exc:
            last_error = exc
            logger.warning("Database not ready yet, retry %s/30.", attempt)
            time.sleep(2)
    raise RuntimeError(f"数据库启动失败：{last_error}")


@app.get("/")
def root():
    index_file = frontend_dist / "index.html"
    if index_file.exists():
        from fastapi.responses import FileResponse

        return FileResponse(index_file)
    return api_response("绩效驱动任务协作平台运行中")


@app.get("/health")
def health():
    return api_response("ok", {"status": "healthy"})


@app.get("/{full_path:path}")
def spa_fallback(full_path: str):
    if full_path.startswith("api/") or full_path.startswith("assets/"):
        return JSONResponse(status_code=404, content={"code": 404, "message": "Not Found", "data": None})
    index_file = frontend_dist / "index.html"
    if index_file.exists():
        from fastapi.responses import FileResponse

        return FileResponse(index_file)
    return api_response("绩效驱动任务协作平台运行中")


@app.exception_handler(BusinessError)
def business_exception_handler(_: Request, exc: BusinessError):
    return JSONResponse(status_code=200, content={"code": exc.code, "message": exc.message, "data": None})


@app.exception_handler(HTTPException)
def http_exception_handler(_: Request, exc: HTTPException):
    message = exc.detail if isinstance(exc.detail, str) else "请求失败"
    return JSONResponse(status_code=exc.status_code, content={"code": exc.status_code, "message": message, "data": None})


@app.exception_handler(RequestValidationError)
def validation_exception_handler(_: Request, exc: RequestValidationError):
    first_error = exc.errors()[0] if exc.errors() else {}
    message = first_error.get("msg") or "参数校验失败"
    field = first_error.get("loc", ["参数"])[-1]
    friendly = f"{field}：{message}" if field else message
    return JSONResponse(status_code=200, content={"code": 422, "message": friendly, "data": None})


@app.exception_handler(Exception)
def generic_exception_handler(_: Request, exc: Exception):
    logger.exception("Unhandled server error")
    return JSONResponse(status_code=500, content={"code": 500, "message": "服务器错误，请稍后重试", "data": None})
