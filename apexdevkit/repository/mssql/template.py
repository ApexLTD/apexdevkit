from dataclasses import dataclass

from apexdevkit.repository.sql import SqlColumnSet, SqlTemplate

from .placeholders import MsSqlKeyPlaceholder, MsSqlValuePlaceholder


@dataclass(frozen=True, kw_only=True)
class MsSqlTemplates(SqlTemplate):
    def insert(self) -> str:
        columns = SqlColumnSet(
            operands=[
                MsSqlKeyPlaceholder().compile(f.name)
                for f in self.fields
                if f.include_in_insert
            ]
        )

        placeholders = SqlColumnSet(
            operands=[
                MsSqlValuePlaceholder().compile(f.name)
                for f in self.fields
                if f.include_in_insert
            ]
        )

        try:
            _ = self.fields.id_name
            output = SqlColumnSet(
                operands=[
                    MsSqlKeyPlaceholder().with_alias().compile(f.name)
                    for f in self.fields
                ]
            )
            where_statement = self.combine(
                f"FROM {self.target}",
                self.fields.where().with_inserted_id(),
            )
        except ValueError:
            output = SqlColumnSet(
                operands=[
                    MsSqlValuePlaceholder().with_alias().compile(f.name)
                    for f in self.fields
                ]
            )
            where_statement = ""

        return self.combine(
            *self.target.insert(),
            f"\n(\n{columns.vertical()}\n)",
            f"VALUES (\n{placeholders.vertical()}\n);",
            f"SELECT\n{output.vertical()}",
            where_statement,
        )
