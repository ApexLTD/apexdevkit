from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any, Self

from apexdevkit.repository.sql import (
    AutoSqlTable,
    SqlField,
    SqlFieldManager,
    SqlFieldSet,
    SqlTable,
    SqlTarget,
)

from .placeholders import SqlitePlaceholder
from .template import SqliteTemplate

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

    from apexdevkit.formatter import Formatter


@dataclass(frozen=True)
class AutoSqliteTable[T](AutoSqlTable[T]):
    @dataclass(frozen=True)
    class Builder:
        table: str = ""

        fields: SqlFieldSet = field(default_factory=SqlFieldSet)
        custom_filters: list[str] = field(default_factory=list)

        @property
        def target(self) -> SqlTarget:
            if not self.table:
                raise ValueError("Cannot build sql table.")

            return SqlTarget(self.table.upper())

        def with_name(self, value: str) -> Self:
            return replace(self, table=value)

        def and_a(self, sql_field: SqlField) -> Self:
            return self.with_a(sql_field=sql_field)

        def with_a(self, sql_field: SqlField) -> Self:
            self.fields.add(sql_field)

            return self

        def with_custom_filters(self, filters: Iterable[str]) -> Self:
            return replace(self, custom_filters=list(filters))

        def build[BT](self, with_a: Formatter[Mapping[str, Any], BT]) -> SqlTable[BT]:
            return AutoSqliteTable(
                fields=self.fields,
                formatter=with_a,
                templates=SqliteTemplate(
                    target=self.target,
                    fields=(
                        SqlFieldManager.Builder()
                        .with_placeholder(SqlitePlaceholder())
                        .with_fields(self.fields)
                        .with_custom_filters(list(self.custom_filters))
                        .build()
                    ),
                ),
            )
