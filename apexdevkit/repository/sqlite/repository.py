from __future__ import annotations

from dataclasses import dataclass, field
from sqlite3 import IntegrityError

from apexdevkit.error import DoesNotExistError
from apexdevkit.repository import Database, Entity
from apexdevkit.repository.sql import SqlRepository

from .connector import SqliteFileConnector


@dataclass(frozen=True, kw_only=True)
class SqliteRepository[T: Entity](SqlRepository[T]):
    db: Database = field(default_factory=lambda: Database(SqliteFileConnector()))

    def __len__(self) -> int:
        raw = self.db.execute(self.table.count_all()).fetch_one()

        return int(raw["n_items"])

    def create(self, item: T) -> T:
        try:
            return self.table.load(self.db.execute(self.table.insert(item)).fetch_one())
        except IntegrityError:  # pragma: no cover
            item = self.table.load(
                self.db.execute(self.table.select_duplicate(item)).fetch_one()
            )
            self.table.exists(item).fire()
            return item

    def read(self, item_id: str) -> T:
        raw = self.db.execute(self.table.select(str(item_id))).fetch_one()

        if not raw:
            raise DoesNotExistError(item_id)

        return self.table.load(raw)

    def update(self, item: T) -> None:
        self.db.execute(self.table.update(item)).fetch_none()

    def delete(self, item_id: str) -> None:
        self.db.execute(self.table.delete(str(item_id))).fetch_none()

    def delete_all(self) -> None:
        self.db.execute(self.table.delete_all()).fetch_none()
