from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from apexdevkit.fastapi import RestfulService

if TYPE_CHECKING:
    from collections.abc import Iterable

    from pypebbles import JsonDict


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
