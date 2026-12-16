from enum import StrEnum
from typing import Annotated

from pydantic import Field
from pypebbles import FluentDict, JsonDict
from pytest_apex import ApprovalCase

from apexdevkit.fastapi.name import RestfulName
from apexdevkit.fastapi.schema import RestfulSchema, Schema, SchemaFields


class Color(StrEnum):
    red = "red"
    green = "green"
    blue = "blue"


class _AppleFields(SchemaFields):
    def readable(self) -> FluentDict[type]:
        return (
            JsonDict()
            .with_a(id=str)
            .and_a(name=str)
            .and_a(color=Annotated[Color, Field(default=Color.red)])
        )


def test(approve: ApprovalCase) -> None:
    schema = RestfulSchema(
        name=RestfulName("apple"),
        fields=_AppleFields(),
        generator=Schema("Apple"),
    )

    models = [
        schema.readable,
        schema.item,
        schema.collection,
        schema.create,
        schema.update,
        schema.replace,
    ]

    for model in models:
        (
            approve.sub_case(model.__name__)
            .json()
            .mapping(model.model_json_schema())
            .verify()
        )
