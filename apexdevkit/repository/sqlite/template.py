from __future__ import annotations

from dataclasses import dataclass

from apexdevkit.repository.sql.operations import SqlColumnSet
from apexdevkit.repository.sql.template import SqlTemplate
from apexdevkit.repository.sqlite.placeholders import (
    SqliteKeyPlaceholder,
    SqliteValuePlaceholder,
)


@dataclass(frozen=True, kw_only=True)
class SqliteTemplate(SqlTemplate):
    def insert(self) -> str:
        columns = SqlColumnSet(
            operands=[
                SqliteKeyPlaceholder().compile(f.name)
                for f in self.fields
                if f.include_in_insert
            ]
        )

        placeholders = SqlColumnSet(
            operands=[
                SqliteValuePlaceholder().compile(f.name)
                for f in self.fields
                if f.include_in_insert
            ]
        )

        return self.combine(
            *self.target.insert(),
            f"\n(\n{columns.vertical()}\n)",
            f"VALUES (\n{placeholders.vertical()}\n)",
            "RETURNING",
            self.fields.columns.vertical(),
        )
