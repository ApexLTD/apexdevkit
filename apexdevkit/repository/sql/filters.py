from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Protocol, Self

from apexdevkit.repository.sql.operations import SqlAnd, SqlOperation, SqlOr

if TYPE_CHECKING:
    from collections.abc import Iterable

    from apexdevkit.repository.sql import SqlField
    from apexdevkit.repository.sql.field import SqlFieldSet
    from apexdevkit.repository.sql.placeholders import SqlPlaceHolder


@dataclass(frozen=True)
class NoFilterFilter:
    def continue_with(self, following: FilterLink) -> FilterLink:
        return following

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return operation


class FilterLink(Protocol):
    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        pass


@dataclass(frozen=True)
class ComboFilter:
    items: list[FilterLink] = field(default_factory=list)

    def append(self, item: FilterLink) -> Self:
        return ComboFilter(items=self.items + [item])

    def prepend(self, item: FilterLink) -> Self:
        return ComboFilter(items=[item] + self.items)

    def compile(self) -> str:
        result = SqlAnd()

        for item in self.items:
            result = item.attach_to(result)

        return result.compile()


@dataclass(frozen=True, kw_only=True)
class ParentFilter:
    parent: SqlField | None
    placeholder: SqlPlaceHolder

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return operation.add(self._filter())

    def _filter(self) -> str:
        if self.parent is None:
            return ""

        return self.placeholder.with_condition(self.parent.parent_value).compile(
            self.parent.name
        )


@dataclass(frozen=True, kw_only=True)
class StandardFilter:
    fields: Iterable[SqlField]
    placeholder: SqlPlaceHolder

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return operation.add_many(self.for_a(item) for item in self.fields)

    def for_a(self, item: SqlField) -> str:
        return (
            SqlOr()
            .add_many(
                self.placeholder.filter(index=index)
                .with_condition(value)
                .compile(item.name)
                for index, value in item.filters
            )
            .compile()
        )


@dataclass(frozen=True, kw_only=True)
class CustomFilter:
    items: Iterable[str] = field(default_factory=list)

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return operation.add_many(self.items)


@dataclass(frozen=True, kw_only=True)
class InsertedIdFilter:
    id_field: SqlField
    placeholder: SqlPlaceHolder

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return operation.add(
            self.placeholder.named(self.id_field.name).compile(
                self.id_field.name
                if self.id_field.include_in_insert
                else "SCOPE_IDENTITY()"
            )
        )


@dataclass(frozen=True, kw_only=True)
class IdFilter:
    fields: SqlFieldSet
    placeholder: SqlPlaceHolder

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        id_field = self.fields.id_field

        compiler = SqlOr().add(
            self.placeholder.named(id_field.name).compile(id_field.name)
        )

        selectable_fields = [
            selectable
            for selectable in self.fields
            if selectable.is_selectable and not selectable.is_id
        ]

        for selectable in selectable_fields:
            compiler.add(self.placeholder.named(selectable.name).compile(id_field.name))

        return operation.add(compiler.compile())
