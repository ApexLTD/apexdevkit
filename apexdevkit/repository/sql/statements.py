from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Self

from pypebbles import FluentDict

from apexdevkit.repository.sql.field import (
    CustomFilter,
    FilterLink,
    IdFilter,
    OrderDirection,
    ParentFilter,
    SqlFieldSet,
    SqlFilter,
    StandardFilter,
)
from apexdevkit.repository.sql.operations import SqlAnd
from apexdevkit.repository.sql.placeholders import (
    MsSqlKeyPlaceholder,
    MsSqlValuePlaceholder,
    PlaceHolder,
    SqliteKeyPlaceholder,
    SqliteValuePlaceholder,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Mapping

    from apexdevkit.repository.sql import SqlField


@dataclass
class SqlFieldManager:
    fields: SqlFieldSet
    custom_filters: list[str]

    placeholder_value: PlaceHolder
    placeholder_key: PlaceHolder

    @property
    def id_name(self) -> str:
        return self.fields.id_field.name

    @property
    def columns(self) -> Iterable[str]:
        return [self.placeholder_key.replace_with(field.name) for field in self.fields]

    @property
    def composite(self) -> list[str]:
        names = [key.name for key in self.fields if key.is_composite]

        return [self.id_name] if len(names) == 0 else names

    @property
    def order(self) -> str:
        fields = [
            f"{item.name} DESC"
            if item.order == OrderDirection.DESCENDING
            else item.name
            for item in self.fields.for_ordering()
        ]

        if not fields:
            return ""

        return "ORDER BY " + ", ".join(fields)

    def __iter__(self) -> Iterator[SqlField]:
        yield from self.fields

    def where(self) -> _Where:
        sql_filter = SqlFilter(
            placeholder_key=self.placeholder_key,
            placeholder_value=self.placeholder_value,
        )

        return _Where(
            ParentFilter(self.fields.parent, filter=sql_filter).continue_with(
                CustomFilter(items=self.custom_filters).continue_with(
                    StandardFilter(
                        fields=self.fields.for_filtering(),
                        filter=sql_filter,
                    )
                )
            )
        )

    def where_statement(
        self,
        *,
        include_id: bool = True,
        read_id: bool = False,
    ) -> str:
        _ = include_id

        sql_filter = SqlFilter(
            placeholder_key=self.placeholder_key,
            placeholder_value=self.placeholder_value,
        )

        return _Where(
            ParentFilter(self.fields.parent, filter=sql_filter).continue_with(
                IdFilter(
                    fields=self.fields,
                    placeholder_value=self.placeholder_value,
                    placeholder_key=self.placeholder_key,
                    read_id=read_id,
                ).continue_with(
                    CustomFilter(items=self.custom_filters).continue_with(
                        StandardFilter(
                            fields=self.fields.for_filtering(),
                            filter=sql_filter,
                        ),
                    ),
                ),
            )
        ).compile()

    def with_fixed(self, raw: Mapping[str, Any]) -> dict[str, Any]:
        return FluentDict(raw).merge(self.fields.as_payload())

    @dataclass
    class Builder:
        placeholder_value: PlaceHolder
        placeholder_key: PlaceHolder

        fields: SqlFieldSet = field(default_factory=SqlFieldSet)
        custom_filters: list[str] = field(default_factory=list)

        @classmethod
        def for_sqlite(cls) -> Self:
            return cls(
                placeholder_key=SqliteKeyPlaceholder(),
                placeholder_value=SqliteValuePlaceholder(),
            )

        @classmethod
        def for_mssql(cls) -> Self:
            return cls(
                placeholder_key=MsSqlKeyPlaceholder(),
                placeholder_value=MsSqlValuePlaceholder(),
            )

        def with_fields(self, fields: SqlFieldSet) -> Self:
            if not fields.contains_id():
                raise ValueError("Id field is not provided!")

            self.fields = fields

            return self

        def with_custom_filters(self, fields: list[str]) -> Self:
            self.custom_filters = fields

            return self

        def build(self) -> SqlFieldManager:
            return SqlFieldManager(
                fields=self.fields,
                custom_filters=self.custom_filters,
                placeholder_value=self.placeholder_value,
                placeholder_key=self.placeholder_key,
            )


@dataclass(frozen=True)
class _Where:
    filter: FilterLink

    def compile(self) -> str:
        clause = self.filter.attach_to(SqlAnd())

        if len(clause) < 1:
            return ""

        return "WHERE " + clause.compile()
