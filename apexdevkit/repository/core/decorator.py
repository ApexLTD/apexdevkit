from collections.abc import Iterable, Iterator
from contextlib import suppress
from dataclasses import dataclass, field

from apexdevkit.error import DoesNotExistError, ExistsError

from .interface import Entity, Repository


class NoRepository[T: Entity](Repository[T]):  # pragma: no cover
    def create(self, item: T) -> T:
        raise NotImplementedError

    def read(self, item_id: str) -> T:
        raise NotImplementedError

    def update(self, item: T) -> None:
        raise NotImplementedError

    def delete(self, item_id: str) -> None:
        raise NotImplementedError

    def __iter__(self) -> Iterator[T]:
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError

    def __contains__(self, item: object) -> bool:
        raise NotImplementedError


@dataclass(frozen=True, kw_only=True)
class RepositoryDecorator[T: Entity](Repository[T]):  # pragma: no cover
    inner: Repository[T] = field(default_factory=NoRepository)

    def create(self, item: T) -> T:
        return self.inner.create(item)

    def read(self, item_id: str) -> T:
        return self.inner.read(item_id)

    def update(self, item: T) -> None:
        self.inner.update(item)

    def delete(self, item_id: str) -> None:
        self.inner.delete(item_id)

    def __iter__(self) -> Iterator[T]:
        return iter(self.inner)

    def __len__(self) -> int:
        return len(self.inner)

    def __contains__(self, item: object) -> bool:
        return item in self.inner


@dataclass(frozen=True, kw_only=True)
class BruteForceBatch[T: Entity](RepositoryDecorator[T]):
    def load(self, source: Iterable[T]) -> Iterable[T]:
        for item in source:
            with suppress(ExistsError):
                yield self.inner.create(item)

    def prune(self, source: Iterable[T]) -> Iterable[T]:
        for item in source:
            with suppress(DoesNotExistError):
                self.inner.delete(item.id)
                yield item

    def renew(self, source: Iterable[T]) -> Iterable[T]:
        for item in source:
            with suppress(DoesNotExistError):
                self.inner.update(item)
                yield item
