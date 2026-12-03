from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any, Self

from pypebbles import FluentDict
from apexdevkit.repository.sql.operations import SqlColumnSet
from apexdevkit.error import ExistsError
from apexdevkit.repository.core import DatabaseCommand
from apexdevkit.repository.sql.field import NotNone, SqlField, SqlFieldSet
from apexdevkit.repository.sql.placeholders import (
    SqliteKeyPlaceholder,
    SqliteValuePlaceholder,
)
from apexdevkit.repository.sql.statements import SqlFieldManager
from apexdevkit.repository.sql.target import SqlTarget

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from apexdevkit.formatter import Formatter


class SqlTable[T]:  # pragma: no cover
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


@dataclass(frozen=True)
class SqliteTableBuilder[T]:
    table: str | None = None
    fields: list[SqlField] | None = None
    custom_filters: list[str] = field(default_factory=list)

    def with_name(self, value: str) -> Self:
        return replace(self, table=value)

    def with_fields(self, value: Iterable[SqlField]) -> Self:
        key_list = list(value)
        if len([key for key in key_list if key.is_id]) != 1:
            raise ValueError("Pass only one identifier key.")
        if len([key for key in key_list if key.is_parent]) > 1:
            raise ValueError("Pass only one parent key.")
        if (
            len(
                [
                    key
                    for key in key_list
                    if not key.is_filter and isinstance(key.fixed_value, NotNone)
                ]
            )
            > 0
        ):
            raise ValueError("Only filter fields can be 'not null'.")

        return replace(self, fields=key_list)

    def with_custom_filters(self, filters: Iterable[str]) -> Self:
        return replace(self, custom_filters=list(filters))

    def build(self, with_a: Formatter[Mapping[str, Any], T]) -> SqlTable[T]:
        if not self.table or not self.fields:
            raise ValueError("Parameter missing.")

        return AutoSqliteTable(
            fields=SqlFieldSet(self.fields),
            formatter=with_a,
            templates=SqlTemplate(
                target=SqlTarget(self.table.upper()),
                fields=(
                    SqlFieldManager.Builder.for_sqlite()
                    .with_fields(SqlFieldSet(self.fields))
                    .with_custom_filters(list(self.custom_filters))
                    .build()
                ),
            ),
        )


@dataclass(frozen=True)
class AutoSqliteTable[T](SqlTable[T]):
    fields: SqlFieldSet
    templates: SqlTemplate
    formatter: Formatter[Mapping[str, Any], T]

    def dump(self, item: T) -> FluentDict[Any]:
        return FluentDict(self.formatter.dump(item))

    def dump_id(self, item_id: str) -> FluentDict[Any]:
        return FluentDict({self.fields.id_field.name: item_id})

    def count_all(self) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.count_all(),
            payload=self.fields.as_payload(),
        )

    def insert(self, item: T) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.insert(),
            payload=self.dump(item).merge(self.fields.as_payload()),
        )

    def select(self, item_id: str) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.select(),
            payload=self.dump_id(item_id).merge(self.fields.as_payload()),
        )

    def select_duplicate(self, item: T) -> DatabaseCommand:
        raw = self.dump(item)

        return DatabaseCommand(
            value=self.templates.select_duplicate(),
            payload=FluentDict(
                {key: raw[key] for key in raw if key in self.fields.composites()}
            ).merge(self.fields.as_payload()),
        )

    def select_all(self) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.select_all(),
            payload=self.fields.as_payload(),
        )

    def update(self, item: T) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.update(),
            payload=self.dump(item).merge(self.fields.as_payload()),
        )

    def delete(self, item_id: str) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.delete(),
            payload=self.dump_id(item_id).merge(self.fields.as_payload()),
        )

    def delete_all(self) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.delete_all(),
            payload=self.fields.as_payload(),
        )

    def load(self, data: Mapping[str, Any]) -> T:
        return self.formatter.load(data)

    def exists(self, duplicate: T) -> ExistsError:
        raw = self.dump(duplicate)
        return ExistsError(duplicate).with_duplicate(
            lambda _: ",".join(
                [f"{key}<{raw[key]}>" for key in raw if key in self.fields.composites()]
            )
        )


@dataclass(frozen=True)
class SqlTemplate:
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
                SqliteValuePlaceholder().compile(key.name)
                for key in self.fields
                if key.include_in_insert
            ]
        )
        output = self.fields.columns.horizontal()

        return self.combine(
            *self.target.insert(),
            "(",
            f"    {columns.horizontal()}",
            ")",
            "VALUES",
            "(",
            f"    {placeholders.horizontal()}",
            ")",
            f"RETURNING {output};",
        )

    def select(self) -> str:
        return self.combine(
            *self.target.select(self.fields.columns.vertical()),
            f"{self.fields.where().with_id()};",
        )

    def select_duplicate(self) -> str:
        duplicates = " AND ".join(
            [f"{field} = :{field}" for field in self.fields.composite]
        )

        return self.combine(
            *self.target.select(self.fields.columns.vertical()),
            f"WHERE {duplicates};",
        )

    def select_all(self) -> str:
        return self.combine(
            *self.target.select(self.fields.columns.vertical()),
            self.fields.where().without_id(),
            self.fields.order(),
        )

    def update(self) -> str:
        return self.combine(
            *self.target.update(),
            self.fields.for_update().vertical(),
            f"{self.fields.where().with_id()};",
        )

    def delete(self) -> str:
        return self.combine(
            *self.target.delete(),
            f"{self.fields.where().with_id()};",
        )

    def delete_all(self) -> str:
        return self.combine(
            *self.target.delete(),
            f"{self.fields.where().without_id()};",
        )
