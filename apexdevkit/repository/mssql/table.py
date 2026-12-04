from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any, Self

from pypebbles import FluentDict

from apexdevkit.error import ExistsError
from apexdevkit.repository.core import DatabaseCommand
from apexdevkit.repository.sql import (
    SqlField,
    SqlFieldManager,
    SqlFieldSet,
    SqlTable,
    SqlTableWrapper,
    SqlTarget,
)

from .placeholders import MsSqlKeyPlaceholder, MsSqlPlaceholder
from .template import MsSqlTemplates

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from apexdevkit.formatter import Formatter


@dataclass(frozen=True, kw_only=True)
class AutoMsSqlTable[T](SqlTable[T]):
    fields: SqlFieldSet
    templates: MsSqlTemplates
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

    def select_duplicate(self, item: T) -> DatabaseCommand:
        return DatabaseCommand(
            value=self.templates.select_duplicate(),
            payload=self.dump(item).merge(self.fields.as_payload()),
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
        return ExistsError(duplicate).with_duplicate(
            lambda _: ",".join(
                f"{key}<{value}>"
                for key, value in self.dump(duplicate)
                .select(*self.fields.composites())
                .items()
            )
        )

    @dataclass(frozen=True)
    class Builder:
        schema: str = ""
        table: str = ""

        fields: SqlFieldSet = field(default_factory=SqlFieldSet)
        custom_filters: list[str] = field(default_factory=list)

        @property
        def target(self) -> SqlTarget:
            if not self.schema or not self.table:
                raise ValueError("Cannot build sql table.")

            return SqlTarget(
                ".".join(
                    MsSqlKeyPlaceholder().compile(item)
                    for item in [self.schema, self.table]
                )
            )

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

        def build[BT](self, with_a: Formatter[Mapping[str, Any], BT]) -> SqlTable[BT]:
            return AutoMsSqlTable[BT](
                fields=self.fields,
                formatter=with_a,
                templates=MsSqlTemplates(
                    target=self.target,
                    fields=(
                        SqlFieldManager.Builder()
                        .with_placeholder(MsSqlPlaceholder())
                        .with_fields(self.fields)
                        .with_custom_filters(list(self.custom_filters))
                        .build()
                    ),
                ),
            )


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
                    "REVERT",
                ]
            ),
            payload=command.payload,
        )
