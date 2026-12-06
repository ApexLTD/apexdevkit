from dataclasses import dataclass, field
from sqlite3 import IntegrityError

from apexdevkit.error import DoesNotExistError
from apexdevkit.repository import Database, Entity
from apexdevkit.repository.sql import SqlRepository

from .connector import SqliteFileConnector


@dataclass(frozen=True, kw_only=True)
class SqliteRepository[T: Entity](SqlRepository[T]):
    db: Database = field(default_factory=lambda: Database(SqliteFileConnector()))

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
