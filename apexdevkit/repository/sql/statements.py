from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Self

from pypebbles import FluentDict

from .field import OrderDirection, SqlFieldSet
from .filters import (
    CustomFilter,
    FilterLink,
    IdFilter,
    InsertedIdFilter,
    ParentFilter,
    StandardFilter,
)
from .operations import SqlAnd, SqlColumnSet
from .placeholders import MsSqlPlaceholder, SqlitePlaceholder, SqlPlaceHolder

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping

    from .field import SqlField


@dataclass
class SqlFieldManager:
    fields: SqlFieldSet
    filters: FilterStatement
    placeholder: SqlPlaceHolder

    def for_update(self) -> SqlColumnSet:
        return SqlColumnSet(
            operands=[
                self.placeholder.preserve_key().named(f.name).compile(f.name)
                for f in self.fields.for_update()
            ]
        )

    @property
    def id_name(self) -> str:
        return self.fields.id_field.name

    @property
    def columns(self) -> SqlColumnSet:
        result = SqlColumnSet()

        for f in self.fields:
            result.add(self.placeholder.key.compile(f.name))

        return result

    @property
    def composite(self) -> list[str]:
        names = [key.name for key in self.fields if key.is_composite]

        return [self.id_name] if len(names) == 0 else names

    def order(self) -> OrderByStatement:
        return OrderByStatement(list(self.fields.for_ordering()))

    def __iter__(self) -> Iterator[SqlField]:
        yield from self.fields

    def where(self) -> WhereStatement:
        return WhereStatement(
            fields=self.fields,
            filters=self.filters,
            placeholder=self.placeholder,
        )

    def with_fixed(self, raw: Mapping[str, Any]) -> dict[str, Any]:
        return FluentDict(raw).merge(self.fields.as_payload())

    @dataclass
    class Builder:
        placeholder: SqlPlaceHolder

        fields: SqlFieldSet = field(default_factory=SqlFieldSet)
        custom_filters: list[str] = field(default_factory=list)

        @classmethod
        def for_sqlite(cls) -> Self:
            return cls(SqlitePlaceholder())

        @classmethod
        def for_mssql(cls) -> Self:
            return cls(MsSqlPlaceholder())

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
                filters=self._filters,
                placeholder=self.placeholder,
            )

        @property
        def _filters(self) -> FilterStatement:
            return (
                FilterStatement()
                .append(
                    ParentFilter(
                        parent=self.fields.parent,
                        placeholder=self.placeholder,
                    )
                )
                .append(
                    CustomFilter(
                        items=self.custom_filters,
                    )
                )
                .append(
                    StandardFilter(
                        fields=list(self.fields.for_filtering()),
                        placeholder=self.placeholder,
                    )
                )
            )


@dataclass(frozen=True)
class OrderByStatement:
    fields: list[SqlField]

    def compile(self) -> str:
        if not self.fields:
            return ""

        fields = [
            f"{item.name} DESC"
            if item.order == OrderDirection.DESCENDING
            else item.name
            for item in self.fields
        ]

        return "ORDER BY " + ", ".join(fields)


@dataclass(frozen=True)
class WhereStatement:
    fields: SqlFieldSet
    filters: FilterStatement
    placeholder: SqlPlaceHolder

    def without_id(self) -> _Where:
        return _Where(self.filters)

    def with_id(self) -> _Where:
        return _Where(
            self.filters.prepend(
                IdFilter(
                    fields=self.fields,
                    placeholder=self.placeholder,
                )
            )
        )

    def with_inserted_id(self) -> _Where:
        return _Where(
            self.filters.prepend(
                InsertedIdFilter(
                    id_field=self.fields.id_field,
                    placeholder=self.placeholder,
                )
            )
        )


@dataclass(frozen=True)
class _Where:
    filter: FilterStatement

    def compile(self) -> str:
        clause = self.filter.compile()

        if len(clause) < 1:
            return ""

        return f"WHERE {clause}"


@dataclass(frozen=True)
class FilterStatement:
    items: list[FilterLink] = field(default_factory=list)

    def append(self, item: FilterLink) -> Self:
        return FilterStatement(items=self.items + [item])

    def prepend(self, item: FilterLink) -> Self:
        return FilterStatement(items=[item] + self.items)

    def compile(self) -> str:
        result = SqlAnd()

        for item in self.items:
            result = item.attach_to(result)

        return result.compile()
