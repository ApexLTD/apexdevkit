from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Protocol, Self

from apexdevkit.repository.sql.operations import SqlAnd, SqlOperation, SqlOr

if TYPE_CHECKING:
    from collections.abc import Iterable

    from apexdevkit.repository.sql import SqlField
    from apexdevkit.repository.sql.field import SqlFieldSet
    from apexdevkit.repository.sql.placeholders import SqlPlaceHolder


@dataclass(frozen=True)
class ComboFilter:
    """Filter links combined with AND. `prepend` and `append` return new filters."""

    items: list[FilterLink] = field(default_factory=list)

    def append(self, item: FilterLink) -> Self:
        return replace(self, items=[*self.items, item])

    def prepend(self, item: FilterLink) -> Self:
        return replace(self, items=[item, *self.items])

    def __str__(self) -> str:
        return str(self.compile())

    def compile(self) -> SqlOperation:
        return SqlAnd().add_many(item.compile() for item in self.items)


class FilterLink(Protocol):
    """One piece of a WHERE condition."""

    def compile(self) -> SqlOperation:
        pass


@dataclass(frozen=True, kw_only=True)
class ParentFilter:
    """Restrict to the parent's value (`IS NULL` for None); empty without a parent."""

    parent: SqlField | None
    placeholder: SqlPlaceHolder

    def compile(self) -> SqlOperation:
        if self.parent is None:
            return SqlAnd()

        return SqlAnd().add(
            self.placeholder.with_condition(self.parent.parent_value).compile(
                self.parent.name
            )
        )


@dataclass(frozen=True, kw_only=True)
class StandardFilter:
    """OR together the values of each filter field, then AND the fields."""

    fields: Iterable[SqlField]
    placeholder: SqlPlaceHolder

    def compile(self) -> SqlOperation:
        return SqlAnd().add_many(self.compile_one(item) for item in self.fields)

    def compile_one(self, item: SqlField) -> SqlOperation:
        return SqlOr().add_many(
            self.placeholder.filter(index=index)
            .with_condition(value)
            .compile(item.name)
            for index, value in item.filters
        )


@dataclass(frozen=True, kw_only=True)
class CustomFilter:
    """Raw SQL conditions supplied by the table builder, combined with AND."""

    items: Iterable[str] = field(default_factory=list)

    def compile(self) -> SqlOperation:
        return SqlAnd().add_many(self.items)


@dataclass(frozen=True, kw_only=True)
class InsertedIdFilter:
    """Match the inserted row: by id, or by `SCOPE_IDENTITY()` if generated."""

    id_field: SqlField
    placeholder: SqlPlaceHolder

    def compile(self) -> SqlOperation:
        return SqlAnd().add(
            self.placeholder.named(self.id_field.name).compile(
                self.id_field.name
                if self.id_field.include_in_insert
                else "SCOPE_IDENTITY()"
            )
        )


@dataclass(frozen=True, kw_only=True)
class IdFilter:
    """Match the item id against the id column and every selectable field."""

    fields: SqlFieldSet
    placeholder: SqlPlaceHolder

    def compile(self) -> SqlOperation:
        return SqlOr().add_many(
            self.placeholder.named(f.name).compile(self.fields.id_field.name)
            for f in self.fields
            if f.is_selectable or f.is_id
        )
