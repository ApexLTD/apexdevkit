from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Protocol, Self

from apexdevkit.repository.sql.operations import SqlOperation, SqlOr

if TYPE_CHECKING:
    from collections.abc import Iterable

    from apexdevkit.repository.sql import SqlField
    from apexdevkit.repository.sql.field import SqlFieldSet
    from apexdevkit.repository.sql.placeholders import KVPlaceHolder


@dataclass(frozen=True)
class NoFilterFilter:
    def continue_with(self, following: FilterLink) -> FilterLink:
        return following

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return operation


class FilterLink(Protocol):
    def continue_with(self, following: FilterLink) -> FilterLink:
        pass

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        pass


@dataclass(frozen=True, kw_only=True)
class FilterLinkBase:
    following: FilterLink = field(default_factory=NoFilterFilter)

    def continue_with(self, following: FilterLink) -> Self:
        return replace(self, following=following)

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return self.following.attach_to(operation)


@dataclass(frozen=True, kw_only=True)
class ParentFilter(FilterLinkBase):
    parent: SqlField | None
    placeholder: KVPlaceHolder

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return super().attach_to(operation.add(self._filter()))

    def _filter(self) -> str:
        if self.parent is None:
            return ""

        return (
            self.placeholder.filter()
            .named(self.parent.name)
            .compile_with(condition=self.parent.parent_value)
        )


@dataclass(frozen=True, kw_only=True)
class StandardFilter(FilterLinkBase):
    fields: Iterable[SqlField]
    placeholder: KVPlaceHolder

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return super().attach_to(
            operation.add_many(
                SqlFilter(self.placeholder).for_a(item) for item in self.fields
            )
        )


@dataclass(frozen=True, kw_only=True)
class CustomFilter(FilterLinkBase):
    items: Iterable[str] = field(default_factory=list)

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return super().attach_to(operation.add_many(self.items))


@dataclass(frozen=True, kw_only=True)
class InsertedIdFilter(FilterLinkBase):
    id_field: SqlField
    placeholder: KVPlaceHolder

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return super().attach_to(
            operation.add(
                self.placeholder.compile(
                    name=self.id_field.name,
                    value=(
                        self.id_field.name
                        if self.id_field.include_in_insert
                        else "SCOPE_IDENTITY()"
                    ),
                )
            )
        )


@dataclass(frozen=True, kw_only=True)
class IdFilter(FilterLinkBase):
    fields: SqlFieldSet
    placeholder: KVPlaceHolder

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        id_field = self.fields.id_field

        compiler = SqlOr().add(
            self.placeholder.compile(
                name=id_field.name,
                value=id_field.name,
            )
        )

        selectable_fields = [
            selectable
            for selectable in self.fields
            if selectable.is_selectable and not selectable.is_id
        ]

        for selectable in selectable_fields:
            compiler.add(
                self.placeholder.compile(
                    name=selectable.name,
                    value=id_field.name,
                )
            )

        return super().attach_to(operation.add(compiler.compile()))


@dataclass(frozen=True)
class SqlFilter:
    placeholder: KVPlaceHolder

    def for_a(self, sql_field: SqlField) -> str:
        return (
            SqlOr()
            .add_many(
                self.placeholder.filter(index=index).replace(
                    key=sql_field.name,
                    value=value,
                )
                for index, value in sql_field.filters
            )
            .compile()
        )
