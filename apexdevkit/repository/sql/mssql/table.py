from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any, Self

from pypebbles import FluentDict

from apexdevkit.error import ExistsError
from apexdevkit.repository.core import DatabaseCommand
from apexdevkit.repository.sql.field import SqlField, SqlFieldSet
from apexdevkit.repository.sql.operations import SqlColumnSet
from apexdevkit.repository.sql.placeholders import (
    MsSqlKeyPlaceholder,
    MsSqlValuePlaceholder,
)
from apexdevkit.repository.sql.statements import SqlFieldManager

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


@dataclass(frozen=True, kw_only=True)
class SqlTableDecorator[T](SqlTable[T]):  # pragma: no cover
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


@dataclass(frozen=True)
class MsSqlTableBuilder[T]:
    schema: str = ""
    table: str = ""

    fields: SqlFieldSet = field(default_factory=SqlFieldSet)
    custom_filters: list[str] = field(default_factory=list)

    @property
    def target(self) -> str:
        if not self.schema or not self.table:
            raise ValueError("Cannot build sql table.")

        return f"[{self.schema}].[{self.table}]"

    def with_schema(self, value: str) -> Self:
        return replace(self, schema=value)

    def with_table(self, value: str) -> Self:
        return replace(self, table=value)

    def and_a(self, sql_field: SqlField) -> Self:
        return self.with_a(sql_field=sql_field)

    def with_a(self, sql_field: SqlField) -> Self:
        self.fields.add(sql_field)

        return self

    def with_custom_filters(self, filters: Iterable[str]) -> Self:
        return replace(self, custom_filters=list(filters))

    def build(self, with_a: Formatter[Mapping[str, Any], T]) -> SqlTable[T]:
        return TableWithRevert(
            inner=AutoMsSqlTable[T](
                fields=self.fields,
                formatter=with_a,
                templates=SqlTemplates(
                    target=self.target,
                    fields=(
                        SqlFieldManager.Builder.for_mssql()
                        .with_fields(self.fields)
                        .with_custom_filters(list(self.custom_filters))
                        .build()
                    ),
                ),
            )
        )


@dataclass(frozen=True, kw_only=True)
class AutoMsSqlTable[T](SqlTable[T]):
    fields: SqlFieldSet
    templates: SqlTemplates
    formatter: Formatter[Mapping[str, Any], T]

    def dump(self, item: T) -> FluentDict[Any]:
        return FluentDict(self.formatter.dump(item))

    def dump_id(self, item_id: str) -> FluentDict[str]:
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
        raw = self.formatter.dump(duplicate)
        return ExistsError(duplicate).with_duplicate(
            lambda _: f"{self.fields.id_field.name}<{raw[self.fields.id_field.name]}>"
        )


@dataclass(frozen=True, kw_only=True)
class SqlTemplates:
    target: str
    fields: SqlFieldManager

    @property
    def columns(self) -> SqlColumnSet:
        return SqlColumnSet(operands=self.fields.columns)

    @staticmethod
    def combine(*sql: Any) -> str:
        return "\n".join([str(line) for line in sql])

    def count_all(self) -> str:
        return self.combine(
            *SqlTarget(self.target).count(),
            self.fields.where().without_id().compile(),
        )

    def insert(self) -> str:
        columns = SqlColumnSet(
            operands=[
                MsSqlKeyPlaceholder().replace_with(f.name)
                for f in self.fields
                if f.include_in_insert
            ]
        )

        placeholders = SqlColumnSet(
            operands=[
                MsSqlValuePlaceholder().replace_with(f.name)
                for f in self.fields
                if f.include_in_insert
            ]
        )

        try:
            _ = self.fields.id_name
            output = SqlColumnSet(
                operands=[
                    MsSqlKeyPlaceholder().with_alias().replace_with(f.name)
                    for f in self.fields
                ]
            )
            where_statement = "\n".join(
                [
                    f"FROM {self.target}",
                    self.fields.where().with_inserted_id().compile(),
                ]
            )
        except ValueError:
            output = SqlColumnSet(
                operands=[
                    MsSqlValuePlaceholder().with_alias().replace_with(f.name)
                    for f in self.fields
                ]
            )
            where_statement = ""

        return self.combine(
            *SqlTarget(self.target).insert(),
            f"\n(\n{columns}\n)",
            f"VALUES (\n{placeholders}\n);",
            f"SELECT\n{output}",
            where_statement,
        )

    def select(self) -> str:
        return self.combine(
            *SqlTarget(self.target).select(self.columns),
            self.fields.where().with_id().compile(),
        )

    def select_all(self) -> str:
        return self.combine(
            *SqlTarget(self.target).select(self.columns),
            self.fields.where().without_id().compile(),
            self.fields.order,
        )

    def update(self) -> str:
        updates = SqlColumnSet(
            operands=[
                f"{f.name} = %({f.name})s"
                for f in self.fields
                if not f.is_id and not f.is_parent and f.include_in_update
            ]
        )

        return self.combine(
            *SqlTarget(self.target).update(),
            f"SET\n{updates}",
            self.fields.where().with_id().compile(),
        )

    def delete(self) -> str:
        return self.combine(
            *SqlTarget(self.target).delete(),
            self.fields.where().with_id().compile(),
        )

    def delete_all(self) -> str:

        return self.combine(
            *SqlTarget(self.target).delete(),
            self.fields.where().without_id().compile(),
        )


@dataclass(frozen=True)
class SqlTarget:
    name: str

    def count(self) -> Iterable[str]:
        yield "SELECT count(*) AS n_items"
        yield f"FROM {self.name}"

    def insert(self) -> Iterable[str]:
        yield "INSERT"
        yield f"INTO {self.name}"

    def select(self, columns: Any) -> Iterable[str]:
        yield "SELECT"
        yield str(columns)
        yield f"FROM {self.name}"

    def update(self) -> Iterable[str]:
        yield f"UPDATE {self.name}"

    def delete(self) -> Iterable[str]:
        yield "DELETE"
        yield f"FROM {self.name}"


@dataclass(frozen=True, kw_only=True)
class SqlTableWrapper[T](SqlTableDecorator[T], ABC):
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

    def update(self, item: T) -> DatabaseCommand:
        return self.wrap(super().update(item))

    def delete(self, item_id: str) -> DatabaseCommand:
        return self.wrap(super().delete(item_id))

    def delete_all(self) -> DatabaseCommand:
        return self.wrap(super().delete_all())


@dataclass(frozen=True, kw_only=True)
class TableWithUser[T](SqlTableWrapper[T]):
    name: str

    def __post_init__(self) -> None:
        if not self.name:
            raise ValueError("username must be provided")

    def wrap(self, command: DatabaseCommand) -> DatabaseCommand:
        return DatabaseCommand(
            "\n".join(
                [
                    f"EXECUTE AS USER = '{self.name}'",
                    command.sql,
                ]
            ),
            payload=command.payload,
        )


@dataclass(frozen=True, kw_only=True)
class TableWithRevert[T](SqlTableWrapper[T]):
    def wrap(self, command: DatabaseCommand) -> DatabaseCommand:
        return DatabaseCommand(
            f"{command.sql}\nREVERT",
            payload=command.payload,
        )
