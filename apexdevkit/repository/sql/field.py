from __future__ import annotations

from dataclasses import dataclass, field, replace
from enum import StrEnum
from typing import TYPE_CHECKING, Any, Self

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Mapping


@dataclass(frozen=True)
class NotNone:
    pass


class OrderDirection(StrEnum):
    NONE = "NONE"
    ASCENDING = "ASC"
    DESCENDING = "DESC"

    def is_descending(self) -> bool:
        return self == OrderDirection.DESCENDING


@dataclass(frozen=True)
class SqlField:
    name: str

    is_id: bool = False
    is_selectable: bool = False
    is_composite: bool = False
    include_in_insert: bool = True
    include_in_update: bool = True

    order: OrderDirection = OrderDirection.NONE

    is_parent: bool = False
    parent_value: Any | None = None

    is_filter: bool = False
    filter_values: list[Any | NotNone | None] = field(default_factory=list)

    is_fixed: bool = False
    fixed_value: Any | None = None

    @property
    def filters(self) -> Iterable[tuple[int, Any | NotNone | None]]:
        yield from enumerate(self.filter_values)

    @classmethod
    def named(cls, name: str) -> Self:
        return cls(name=name)

    def as_id(self) -> Self:
        return replace(self, is_id=True)

    def selectable(self) -> Self:
        return replace(self, is_selectable=True)

    def composite(self) -> Self:
        return replace(self, is_composite=True)

    def order_by(self, *, descending: bool = False) -> Self:
        return replace(
            self,
            order=OrderDirection.DESCENDING if descending else OrderDirection.ASCENDING,
        )

    def derive_on_insert(self) -> Self:
        return replace(self, include_in_insert=False)

    def not_editable(self) -> Self:
        return replace(self, include_in_update=False)

    def parent(self, value: Any | None) -> Self:
        return replace(self, is_parent=True, parent_value=value)

    def filter(self, values: list[Any | NotNone | None]) -> Self:
        return replace(self, is_filter=True, filter_values=values)

    def fixed(self, value: Any | None) -> Self:
        return replace(self, is_fixed=True, fixed_value=value)


@dataclass(frozen=True)
class SqlFieldSet:
    items: list[SqlField] = field(default_factory=list)

    def __iter__(self) -> Iterator[SqlField]:
        return iter(self.items)

    @property
    def id_field(self) -> SqlField:
        for item in self.items:
            if item.is_id:
                return item

        raise RuntimeError("FieldSet does not contain Id field.")

    @property
    def parent(self) -> SqlField | None:
        for item in self.items:
            if item.is_parent:
                return item

        return None

    def contains_id(self) -> bool:
        return any(i.is_id for i in self.items)

    def add(self, item: SqlField) -> Self:
        self.items.append(self.validate(item))

        return self

    def validate(self, item: SqlField) -> SqlField:
        if item.is_id and self.contains_id():
            raise ValueError("Pass only one identifier key.")

        if item.is_parent and any(i.is_parent for i in self.items):
            raise ValueError("Pass only one parent key.")

        if not item.is_filter and isinstance(item.fixed_value, NotNone):
            raise ValueError("Only filter fields can be 'not null'.")

        return item

    def for_ordering(self) -> Iterable[SqlField]:
        return (item for item in self.items if item.order != OrderDirection.NONE)

    def for_filtering(self) -> Iterable[SqlField]:
        return (item for item in self.items if item.is_filter and item.filter_values)

    def for_update(self) -> Iterable[SqlField]:
        return (
            item
            for item in self.items
            if not item.is_id and not item.is_parent and item.include_in_update
        )

    def as_payload(self) -> Mapping[str, Any]:
        payload = {}

        for item in self.items:
            if item.is_parent:
                payload[item.name] = item.parent_value

            if item.is_fixed:
                payload[item.name] = item.fixed_value

            if item.is_filter:
                for index, value in enumerate(item.filter_values):
                    if value is not None and not isinstance(value, NotNone):
                        payload[item.name + "_filter_" + str(index)] = value

        return payload

    def composites(self) -> Iterable[str]:
        names = [key.name for key in self.items if key.is_composite]

        return [self.id_field.name] if len(names) == 0 else names
