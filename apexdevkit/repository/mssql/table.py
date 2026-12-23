from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any, Self

from apexdevkit.repository.core import DatabaseCommand
from apexdevkit.repository.sql import (
    AutoSqlTable,
    SqlField,
    SqlFieldManager,
    SqlFieldSet,
    SqlTableWrapper,
    SqlTarget,
)

from .placeholders import MsSqlKeyPlaceholder, MsSqlPlaceholder
from .template import MsSqlTemplates

if TYPE_CHECKING:
    from collections.abc import Iterable

    from apexdevkit.formatter import Formatter


@dataclass(frozen=True, kw_only=True)
class AutoMsSqlTable:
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

    def build[BT](self, with_a: Formatter[Mapping[str, Any], BT]) -> AutoSqlTable[BT]:
        return AutoSqlTable[BT](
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


_USER_KEY = "execute_as_user"


@dataclass(frozen=True, kw_only=True)
class TableWithUser[T](SqlTableWrapper[T]):
    name: str

    def __post_init__(self) -> None:
        if not self.name:
            raise ValueError("Username must be provided!")

    def wrap(self, command: DatabaseCommand) -> DatabaseCommand:
        if not isinstance(command.payload, Mapping):
            raise TypeError("Payload must be a mapping to run as a user.")

        if _USER_KEY in command.payload:
            raise ValueError(f"Payload key '{_USER_KEY}' is reserved.")

        return DatabaseCommand(
            "\n".join(
                [
                    f"EXECUTE AS USER = %({_USER_KEY})s",
                    command.sql,
                    "REVERT",
                ]
            ),
            payload={**command.payload, _USER_KEY: self.name},
        )
