from typing import Any

from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse


def api_response(message: str = "成功", data: Any = None, code: int = 200, status_code: int = 200):
    payload = {"code": code, "message": message, "data": data}
    return JSONResponse(status_code=status_code, content=jsonable_encoder(payload))
