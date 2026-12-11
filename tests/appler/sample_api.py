from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any
from unittest.mock import MagicMock

from pypebbles import JsonDict

from apexdevkit.fastapi.schema import SchemaFields
from apexdevkit.fastapi.service import RestfulService
from tests.appler import Apple, Color, Name

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping


class AppleFields(SchemaFields):
    def readable(self) -> JsonDict:
        return (
            JsonDict()
            .with_a(id=str)
            .and_a(name=JsonDict().with_a(common=str).and_a(scientific=str))
            .and_a(color=str)
        )

    def editable(self) -> JsonDict:
        return self.readable().select("name")


class PriceFields(SchemaFields):
    def readable(self) -> JsonDict:
        return JsonDict().with_a(id=str).and_a(value=int)


class AppleFormatter:
    def load(self, source: Mapping[str, Any]) -> Apple:
        result = Apple(
            name=Name(
                common=source["name"]["common"],
                scientific=source["name"]["scientific"],
            ),
            color=Color(source["color"]),
        )

        return replace(result, id=source.get("id", result.id))

    def dump(self, target: Apple) -> Mapping[str, Any]:
        return {
            "id": target.id,
            "name": {
                "scientific": target.name.scientific,
                "common": target.name.common,
            },
            "color": target.color.value,
        }


@dataclass(frozen=True)
class SuccessfulService(RestfulService[Apple]):
    always_return: Apple

    log: MagicMock = field(default_factory=MagicMock)

    def create_one(self, item: Apple) -> Apple:
        self.log(create_one=item)

        return self.always_return

    def read_one(self, with_id: str) -> Apple:
        self.log(read_one=with_id)

        return self.always_return

    def read_many(self, query: JsonDict) -> Iterable[Apple]:
        self.log(read_many=query)

        return [self.always_return]

    def read_all(self) -> Iterable[Apple]:
        self.log(read_all=None)

        return [self.always_return]

    def update_one(self, item: Apple) -> Apple:
        self.log(update_one=item)

        return self.always_return

    def replace_one(self, item: Apple) -> Apple:
        self.log(replace_one=item)

        return self.always_return

    def delete_one(self, with_id: str) -> Apple:
        self.log(delete_one=with_id)

        return self.always_return


@dataclass(frozen=True)
class FailingService(RestfulService[Any]):
    error: Exception | type[Exception]

    def create_one(self, item: Any) -> Any:
        _ = item

        raise self.error

    def read_one(self, *, with_id: str) -> Any:
        _ = with_id

        raise self.error

    def read_all(self) -> Iterable[Any]:
        raise self.error

    def read_many(self, query: JsonDict) -> Iterable[Any]:
        _ = query

        raise self.error

    def update_one(self, item: Any) -> Any:
        _ = item

        raise self.error

    def delete_one(self, with_id: str) -> Any:
        _ = with_id

        raise self.error
