from collections.abc import Iterator
from dataclasses import dataclass

from apexdevkit.repository import Database, Entity, Repository
from apexdevkit.repository.core import ContainsMixin

from .table import SqlTable


@dataclass(frozen=True, kw_only=True)
class SqlRepository[T: Entity](ContainsMixin, Repository[T]):
    table: SqlTable[T]
    db: Database

    def __iter__(self) -> Iterator[T]:
        for raw in self.db.execute(self.table.select_all()).fetch_all():
            yield self.table.load(raw)
