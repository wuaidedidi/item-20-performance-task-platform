from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ApiResult(BaseModel):
    code: int = 200
    message: str = "成功"
    data: object | None = None
