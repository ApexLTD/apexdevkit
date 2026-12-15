from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from apexdevkit.error import ExistsError

if TYPE_CHECKING:
    from collections.abc import Mapping

    from apexdevkit.repository import DatabaseCommand


class SqlTable[T]:  # pragma: no cover
    """Builds one `DatabaseCommand` (SQL text plus parameters) per repository operation.

    The methods raise `NotImplementedError`. `AutoSqlTable` implements them from field
    declarations; `SqlTableDecorator` and `SqlTableWrapper` wrap another table.
    """

    def count_all(self) -> DatabaseCommand:
        raise NotImplementedError

    def insert(self, item: T) -> DatabaseCommand:
        raise NotImplementedError

    def select(self, item_id: str) -> DatabaseCommand:
        raise NotImplementedError

    def select_duplicate(self, item: T) -> DatabaseCommand:
        raise NotImplementedError

    def select_all(self) -> DatabaseCommand:
        raise NotImplementedError

    def update(self, item: T) -> DatabaseCommand:
        raise NotImplementedError

    def delete(self, item_id: str) -> DatabaseCommand:
        raise NotImplementedError

    def delete_all(self) -> DatabaseCommand:
        raise NotImplementedError

    def load(self, data: Mapping[str, Any]) -> T:
        raise NotImplementedError

    def exists(self, duplicate: T) -> ExistsError:
        return ExistsError(duplicate).with_duplicate(lambda _: "Unknown")


@dataclass(frozen=True, kw_only=True)
class SqlTableDecorator[T](SqlTable[T]):  # pragma: no cover
    """SqlTable that forwards every call to `inner`. Subclass it to change some."""

    inner: SqlTable[T]

    def count_all(self) -> DatabaseCommand:
        return self.inner.count_all()

    def insert(self, item: T) -> DatabaseCommand:
        return self.inner.insert(item)

    def select(self, item_id: str) -> DatabaseCommand:
        return self.inner.select(item_id)

    def select_duplicate(self, item: T) -> DatabaseCommand:
        return self.inner.select_duplicate(item)

    def select_all(self) -> DatabaseCommand:
        return self.inner.select_all()

    def update(self, item: T) -> DatabaseCommand:
        return self.inner.update(item)

    def delete(self, item_id: str) -> DatabaseCommand:
        return self.inner.delete(item_id)

    def delete_all(self) -> DatabaseCommand:
        return self.inner.delete_all()

    def load(self, data: Mapping[str, Any]) -> T:
        return self.inner.load(data)

    def exists(self, duplicate: T) -> ExistsError:
        return self.inner.exists(duplicate)


@dataclass(frozen=True, kw_only=True)
class SqlTableWrapper[T](SqlTableDecorator[T], ABC):
    """SqlTableDecorator that passes every command it builds through `wrap`.

    Use it to add something around each statement, as `TableWithUser` does for MSSQL.
    """

    @abstractmethod
    def wrap(self, command: DatabaseCommand) -> DatabaseCommand:
        pass

    def count_all(self) -> DatabaseCommand:
        return self.wrap(super().count_all())

    def insert(self, item: T) -> DatabaseCommand:
        return self.wrap(super().insert(item))

    def select(self, item_id: str) -> DatabaseCommand:
        return self.wrap(super().select(item_id))

    def select_all(self) -> DatabaseCommand:
        return self.wrap(super().select_all())

    def select_duplicate(self, item: T) -> DatabaseCommand:
        return self.wrap(super().select_duplicate(item))

    def update(self, item: T) -> DatabaseCommand:
        return self.wrap(super().update(item))

    def delete(self, item_id: str) -> DatabaseCommand:
        return self.wrap(super().delete(item_id))

    def delete_all(self) -> DatabaseCommand:
        return self.wrap(super().delete_all())
