from __future__ import annotations

from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any, Protocol, Self
from uuid import uuid4

from apexdevkit.formatter import DataclassFormatter


def _uuid() -> str:
    return str(uuid4())


@dataclass(frozen=True, kw_only=True)
class Entity:
    id: str = field(default_factory=_uuid)
    idempotency_id: str | None = field(default=None)

    @classmethod
    def make(cls, using: Callable[[], Mapping[str, Any]]) -> Self:
        return cls.load(using())

    @classmethod
    def load(cls, raw: Mapping[str, Any]) -> Self:
        return cls.formatter().load(raw)

    @classmethod
    def formatter(cls) -> DataclassFormatter[Self]:
        return DataclassFormatter(cls)


class Repository[T: Entity](Collection[T], Protocol):
    def create(self, item: T) -> T:
        pass

    def read(self, item_id: str) -> T:
        pass

    def update(self, item: T) -> None:
        pass

    def delete(self, item_id: str) -> None:
        pass


class BatchRepository[T: Entity](Repository[T], Protocol):
    def load(self, source: Iterable[T]) -> Iterable[T]:
        pass

    def prune(self, source: Iterable[T]) -> Iterable[T]:
        pass

    def renew(self, source: Iterable[T]) -> Iterable[T]:
        pass
