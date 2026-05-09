from typing import Any, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


def dump_schema(schema: type[T], data: Any) -> dict:
    return schema.model_validate(data).model_dump(mode="json")


def dump_schema_list(schema: type[T], data_list: list[Any]) -> list[dict]:
    return [dump_schema(schema, item) for item in data_list]
