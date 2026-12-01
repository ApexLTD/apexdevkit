from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any, Protocol, Self

from apexdevkit.repository.sql import NotNone, SqlField
from apexdevkit.repository.sql.operations import SqlOperation, SqlOr

if TYPE_CHECKING:
    from collections.abc import Iterable

    from apexdevkit.repository.sql.field import SqlFieldSet
    from apexdevkit.repository.sql.placeholders import PlaceHolder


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
    placeholder: FilterPlaceholder

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return super().attach_to(operation.add(self._filter()))

    def _filter(self) -> str:
        if self.parent is None:
            return ""

        return self.placeholder.replace(
            key=self.parent.name,
            value=self.parent.parent_value,
        )


@dataclass(frozen=True, kw_only=True)
class StandardFilter(FilterLinkBase):
    fields: Iterable[SqlField]
    placeholder: FilterPlaceholder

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

    placeholder_key: PlaceHolder
    placeholder_value: PlaceHolder

    @property
    def placeholder(self) -> Placeholder:
        return Placeholder(
            key=self.placeholder_key,
            value=self.placeholder_value,
        )

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return super().attach_to(
            operation.add(
                SqlOr()
                .add(
                    self.placeholder.replace_with(
                        name=self.id_field.name,
                        value=(
                            self.id_field.name
                            if self.id_field.include_in_insert
                            else "SCOPE_IDENTITY()"
                        ),
                    )
                )
                .compile()
            )
        )


@dataclass(frozen=True, kw_only=True)
class IdFilter(FilterLinkBase):
    fields: SqlFieldSet

    placeholder_key: PlaceHolder
    placeholder_value: PlaceHolder

    @property
    def placeholder(self) -> Placeholder:
        return Placeholder(
            key=self.placeholder_key,
            value=self.placeholder_value,
        )

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        id_field = self.fields.id_field

        compiler = SqlOr().add(self.placeholder.replace_with(id_field.name))

        selectable_fields = [
            selectable
            for selectable in self.fields
            if selectable.is_selectable and not selectable.is_id
        ]

        for selectable in selectable_fields:
            compiler.add(self.placeholder.replace_with(selectable.name, id_field.name))

        return super().attach_to(operation.add(compiler.compile()))


@dataclass(frozen=True)
class Placeholder:
    key: PlaceHolder
    value: PlaceHolder

    def replace_with(self, name: str, value: str = ""):
        return (
            f"{self.key.replace_with(name)} = {self.value.replace_with(value or name)}"
        )


@dataclass(frozen=True)
class SqlFilter:
    placeholder: FilterPlaceholder

    def for_a(self, sql_field: SqlField) -> str:
        return (
            SqlOr()
            .add_many(
                self.placeholder.replace(
                    key=sql_field.name,
                    value=value,
                    index=index,
                )
                for index, value in sql_field.filters
            )
            .compile()
        )


@dataclass(frozen=True)
class FilterPlaceholder:
    key: PlaceHolder
    value: PlaceHolder

    def replace(self, key: str, value: Any, index: int = -1) -> str:
        if value is None:
            return self.key.is_null(key)

        if isinstance(value, NotNone):
            return self.key.is_not_null(key)

        return (
            self.key.replace_with(key)
            + " = "
            + self.value.replace_with(key + (f"_filter_{index}" if index >= 0 else ""))
        )
