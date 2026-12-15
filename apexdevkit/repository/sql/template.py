from dataclasses import dataclass
from typing import Any

from .statements import SqlFieldManager
from .target import SqlTarget


@dataclass(frozen=True, kw_only=True)
class SqlTemplate:
    """Assembles the SQL text of each operation from a target and a field manager.

    `insert` depends on the database, so it raises `NotImplementedError` here and is
    provided by `SqliteTemplate` and `MsSqlTemplates`.
    """

    target: SqlTarget
    fields: SqlFieldManager

    @staticmethod
    def combine(*sql: Any) -> str:
        return "\n".join([str(line) for line in sql])

    def count_all(self) -> str:
        return self.combine(
            *self.target.count(),
            self.fields.where().without_id(),
        )

    def select(self) -> str:
        return self.combine(
            *self.target.select(self.fields.columns.vertical()),
            self.fields.where().with_id(),
        )

    def select_all(self) -> str:
        return self.combine(
            *self.target.select(self.fields.columns.vertical()),
            self.fields.where().without_id(),
            self.fields.order(),
        )

    def select_duplicate(self) -> str:
        return self.combine(
            *self.target.select(self.fields.columns.vertical()),
            self.fields.where().duplicate(),
        )

    def update(self) -> str:
        return self.combine(
            *self.target.update(),
            self.fields.for_update().vertical(),
            self.fields.where().with_id(),
        )

    def delete(self) -> str:
        return self.combine(
            *self.target.delete(),
            self.fields.where().with_id(),
        )

    def delete_all(self) -> str:
        return self.combine(
            *self.target.delete(),
            self.fields.where().without_id(),
        )

    def insert(self) -> str:
        raise NotImplementedError
