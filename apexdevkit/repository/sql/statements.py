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
from .placeholders import (
    FilterPlaceholder,
    KVPlaceHolder,
    MsSqlKeyPlaceholder,
    MsSqlValuePlaceholder,
    PlaceHolder,
    SqliteKeyPlaceholder,
    SqliteValuePlaceholder,
)

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping

    from .field import SqlField


@dataclass
class SqlFieldManager:
    fields: SqlFieldSet
    filters: FilterLink

    placeholder_value: PlaceHolder
    placeholder_key: PlaceHolder

    def for_update(self) -> SqlColumnSet:
        return SqlColumnSet(
            operands=[
                KVPlaceHolder(
                    key=self.placeholder_key,
                    value=self.placeholder_value,
                )
                .preserve_key()
                .compile(f.name)
                for f in self.fields
                if not f.is_id and not f.is_parent and f.include_in_update
            ]
        )

    @property
    def id_name(self) -> str:
        return self.fields.id_field.name

    @property
    def columns(self) -> SqlColumnSet:
        result = SqlColumnSet()

        for f in self.fields:
            result.add(self.placeholder_key.replace_with(f.name))

        return result

    @property
    def composite(self) -> list[str]:
        names = [key.name for key in self.fields if key.is_composite]

        return [self.id_name] if len(names) == 0 else names

    @property
    def order(self) -> str:
        return OrderByStatement(list(self.fields.for_ordering())).compile()

    def __iter__(self) -> Iterator[SqlField]:
        yield from self.fields

    def where(self) -> WhereStatement:
        return WhereStatement(
            fields=self.fields,
            filters=self.filters,
            placeholder_key=self.placeholder_key,
            placeholder_value=self.placeholder_value,
        )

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
                placeholder_value=self.placeholder_value,
                placeholder_key=self.placeholder_key,
                filters=self._filters,
            )

        @property
        def _filters(self) -> FilterLink:
            placeholder = FilterPlaceholder(
                key=self.placeholder_key,
                value=self.placeholder_value,
            )

            return ParentFilter(
                parent=self.fields.parent,
                placeholder=placeholder,
            ).continue_with(
                CustomFilter(items=self.custom_filters).continue_with(
                    StandardFilter(
                        fields=list(self.fields.for_filtering()),
                        placeholder=placeholder,
                    ),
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
    filters: FilterLink

    placeholder_value: PlaceHolder
    placeholder_key: PlaceHolder

    def without_id(self) -> _Where:
        return _Where(self.filters)

    def with_id(self) -> _Where:
        return _Where(
            IdFilter(
                fields=self.fields,
                placeholder=KVPlaceHolder(
                    key=self.placeholder_key,
                    value=self.placeholder_value,
                ),
            ).continue_with(self.filters)
        )

    def with_inserted_id(self) -> _Where:
        return _Where(
            InsertedIdFilter(
                id_field=self.fields.id_field,
                placeholder=KVPlaceHolder(
                    key=self.placeholder_key,
                    value=self.placeholder_value,
                ),
            ).continue_with(self.filters)
        )


@dataclass(frozen=True)
class _Where:
    filter: FilterLink

    def compile(self) -> str:
        clause = self.filter.attach_to(SqlAnd())

        if len(clause) < 1:
            return ""

        return f"WHERE {clause.compile()}"
