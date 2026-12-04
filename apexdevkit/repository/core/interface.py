from __future__ import annotations

from collections.abc import Callable, Collection, Iterable
from dataclasses import dataclass, field
from typing import Protocol, TypeVar
from uuid import uuid4


def _uuid() -> str:
    return str(uuid4())


@dataclass(frozen=True, kw_only=True)
class Entity:
    id: str = field(default_factory=_uuid)
    idempotency_id: str | None = field(default=None)


ItemT = TypeVar("ItemT", bound=Entity)
KeyFn = Callable[[ItemT], str]


class Repository[T: Entity](Collection[T], Protocol):  # pragma: no cover
    def create(self, item: T) -> T:
        pass

    def read(self, item_id: str) -> T:
        pass

    def update(self, item: T) -> None:
        pass

    def delete(self, item_id: str) -> None:
        pass


class BatchRepository[T: Entity](Repository[T], Protocol):  # pragma: no cover
    def load(self, source: Iterable[T]) -> Iterable[T]:
        pass

    def prune(self, source: Iterable[T]) -> Iterable[T]:
        pass

    def renew(self, source: Iterable[T]) -> Iterable[T]:
        pass
