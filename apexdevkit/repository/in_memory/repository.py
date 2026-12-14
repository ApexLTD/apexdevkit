from __future__ import annotations

from contextlib import suppress
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from apexdevkit.error import DoesNotExistError, ExistsError
from apexdevkit.key_fn import AttributeKey
from apexdevkit.repository.core import ContainsMixin, Entity, Repository

from .store import InMemoryByteStore, KeyValueStore

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator


@dataclass(frozen=True)
class InMemoryRepository[T: Entity](ContainsMixin, Repository[T]):
    store: KeyValueStore[T] = field(default_factory=InMemoryByteStore)
    keys: list[Callable[[T], str]] = field(default_factory=lambda: [AttributeKey("id")])

    def and_key(self, function: Callable[[T], str]) -> InMemoryRepository[T]:
        return self.with_key(function)  # pragma: no cover

    def with_key(self, function: Callable[[T], str]) -> InMemoryRepository[T]:
        self.keys.append(function)

        return self

    def and_seeded(self, *items: T) -> InMemoryRepository[T]:
        return self.with_seeded(*items)  # pragma: no cover

    def with_seeded(self, *items: T) -> InMemoryRepository[T]:
        for seed in items:
            with suppress(ExistsError):
                self.create(seed)

        return self

    def create(self, item: T) -> T:
        self._ensure_does_not_exist(item)
        self.store.set(item.id, item)

        return item

    def _ensure_does_not_exist(self, new: T) -> None:
        for existing in self:
            for key in self.keys:
                if key(new) == key(existing):
                    ExistsError(existing).with_duplicate(key).fire()

    def update(self, item: T) -> None:
        self.delete(item.id)
        self.create(item)

    def delete(self, item_id: str) -> None:
        item = self.read(item_id)
        self.store.drop(item.id)

    def read(self, item_id: str) -> T:
        for key in self.keys:
            for item in self:
                if key(item) == str(item_id):
                    return item

        raise DoesNotExistError(item_id)

    def __iter__(self) -> Iterator[T]:
        return iter(self.store.values())

    def __len__(self) -> int:
        return self.store.count()
