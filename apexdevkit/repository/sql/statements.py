from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any, Self

from .field import SqlFieldSet
from .filters import (
    ComboFilter,
    CustomFilter,
    IdFilter,
    InsertedIdFilter,
    ParentFilter,
    StandardFilter,
)
from .operations import SqlAnd, SqlColumnSet
from .placeholders import SqlPlaceHolder

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .field import SqlField


@dataclass(frozen=True)
class SqlFieldManager:
    """Renders the pieces of a statement from the fields: columns, SET, ORDER BY, WHERE.

    Build it with `SqlFieldManager.Builder`, which requires an id field.
    """

    fields: SqlFieldSet
    filters: ComboFilter
    placeholder: SqlPlaceHolder

    def for_update(self) -> SqlColumnSet:
        return SqlColumnSet(
            operands=[
                self.placeholder.preserve_key().named(f.name).compile(f.name)
                for f in self.fields.for_update()
            ]
        )

    def for_ordering(self) -> SqlColumnSet:
        return SqlColumnSet(
            operands=[
                f"{item.name} DESC" if item.order.is_descending() else item.name
                for item in self.fields.for_ordering()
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

    def order(self) -> Compiled:
        return Clause.named("ORDER BY").compile(self.for_ordering().horizontal())

    def __iter__(self) -> Iterator[SqlField]:
        yield from self.fields

    def where(self) -> WhereStatement:
        return WhereStatement(
            fields=self.fields,
            filters=self.filters,
            placeholder=self.placeholder,
        )

    @dataclass(frozen=True)
    class Builder:
        fields: SqlFieldSet = field(default_factory=SqlFieldSet)
        custom_filters: list[str] = field(default_factory=list)
        placeholder: SqlPlaceHolder = field(default_factory=SqlPlaceHolder.bare)

        def with_placeholder(self, placeholder: SqlPlaceHolder) -> Self:
            return replace(self, placeholder=placeholder)

        def with_fields(self, fields: SqlFieldSet) -> Self:
            if not fields.contains_id():
                raise ValueError("Id field is not provided!")

            return replace(self, fields=fields)

        def with_custom_filters(self, fields: list[str]) -> Self:
            return replace(self, custom_filters=fields)

        def build(self) -> SqlFieldManager:
            return SqlFieldManager(
                fields=self.fields,
                placeholder=self.placeholder,
                filters=(
                    ComboFilter()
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
                ),
            )


@dataclass(frozen=True)
class WhereStatement:
    """The WHERE clause: by id, without id, for the inserted row, or for duplicates.

    Parent, custom and filter conditions are included in all but `duplicate`.
    """

    fields: SqlFieldSet
    filters: ComboFilter
    placeholder: SqlPlaceHolder

    @property
    def clause(self) -> Clause:
        return Clause.named("WHERE")

    def without_id(self) -> Compiled:
        return self.clause.compile(self.filters)

    def with_id(self) -> Compiled:
        return self.clause.compile(
            self.filters.prepend(
                IdFilter(
                    fields=self.fields,
                    placeholder=self.placeholder,
                )
            )
        )

    def with_inserted_id(self) -> Compiled:
        return self.clause.compile(
            self.filters.prepend(
                InsertedIdFilter(
                    id_field=self.fields.id_field,
                    placeholder=self.placeholder,
                )
            )
        )

    def duplicate(self) -> Compiled:
        return self.clause.compile(
            SqlAnd().add_many(
                self.placeholder.named(name).compile(name)
                for name in self.fields.composites()
            )
        )


@dataclass(frozen=True)
class Clause:
    """A statement keyword. `compile` gives an empty result without an argument."""

    name: str

    @classmethod
    def named(cls, name: str) -> Self:
        return cls(name)

    def compile(self, argument: Any) -> Compiled:
        clause = str(argument)

        return Compiled(clause and f"{self.name} {clause}")


@dataclass(frozen=True)
class Compiled:
    """A piece of SQL text that has been rendered."""

    value: Any

    def __str__(self) -> str:
        return str(self.value)
