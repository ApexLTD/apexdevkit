from collections.abc import Iterator
from dataclasses import dataclass

from apexdevkit.repository import Database, Entity, Repository
from apexdevkit.repository.core import ContainsMixin

from .table import SqlTable


@dataclass(frozen=True, kw_only=True)
class SqlRepository[T: Entity](ContainsMixin, Repository[T]):
    """Repository that runs the commands of a `SqlTable` on a `Database`.

    It implements iteration, `len`, `update`, `delete` and `delete_all`. `create` and
    `read` are left to the backend subclasses (`SqliteRepository`, `MsSqlRepository`),
    which translate database errors into `ExistsError` and `DoesNotExistError`.
    """

    table: SqlTable[T]
    db: Database

    def __iter__(self) -> Iterator[T]:
        for raw in self.db.execute(self.table.select_all()).fetch_all():
            yield self.table.load(raw)

    def __len__(self) -> int:
        raw = self.db.execute(self.table.count_all()).fetch_one()

        return int(raw["n_items"])

    def update(self, item: T) -> None:
        self.db.execute(self.table.update(item)).fetch_none()

    def delete(self, item_id: str) -> None:
        self.db.execute(self.table.delete(item_id)).fetch_none()

    def delete_all(self) -> None:
        self.db.execute(self.table.delete_all()).fetch_none()
