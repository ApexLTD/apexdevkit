from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field, replace
from enum import StrEnum
from typing import TYPE_CHECKING, Any, Protocol, Self

from pypebbles import FluentDict

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Mapping


@dataclass(frozen=True)
class NotNone:
    pass


class OrderDirection(StrEnum):
    NONE = "NONE"
    ASCENDING = "ASC"
    DESCENDING = "DESC"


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
        return _Where(
            ParentFilter(
                self.fields.parent,
                filter=(
                    SqlFilter(
                        placeholder_key=self.placeholder_key,
                        placeholder_value=self.placeholder_value,
                    )
                ),
                following=CustomFilter(
                    items=self.custom_filters,
                    following=StandardFilter(
                        fields=self.fields.for_filtering(),
                        filter=(
                            SqlFilter(
                                placeholder_key=self.placeholder_key,
                                placeholder_value=self.placeholder_value,
                            )
                        ),
                    ),
                ),
            )
        )

    def where_statement(
        self,
        *,
        include_id: bool = True,
        read_id: bool = False,
    ) -> str:
        _ = include_id

        return _Where(
            ParentFilter(
                self.fields.parent,
                filter=SqlFilter(
                    placeholder_key=self.placeholder_key,
                    placeholder_value=self.placeholder_value,
                ),
                following=IdFilter(
                    fields=self.fields,
                    placeholder_value=self.placeholder_value,
                    placeholder_key=self.placeholder_key,
                    read_id=read_id,
                    following=CustomFilter(
                        items=self.custom_filters,
                        following=StandardFilter(
                            fields=self.fields.for_filtering(),
                            filter=SqlFilter(
                                placeholder_key=self.placeholder_key,
                                placeholder_value=self.placeholder_value,
                            ),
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


@dataclass(frozen=True)
class ParentFilter:
    parent: SqlField | None
    filter: SqlFilter

    following: FilterLink = field(default_factory=NoFilterFilter)

    def continue_with(self, following: FilterLink) -> FilterLink:
        return replace(self, following=following)

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return self.following.attach_to(operation.add(self._filter()))

    def _filter(self) -> str:
        if self.parent is None:
            return ""

        return FilterPlaceholder(
            key=self.filter.placeholder_key,
            value=self.filter.placeholder_value,
        ).replace(
            key=self.parent.name,
            value=self.parent.parent_value,
        )


@dataclass(frozen=True)
class StandardFilter:
    fields: Iterable[SqlField]
    filter: SqlFilter

    following: FilterLink = field(default_factory=NoFilterFilter)

    def continue_with(self, following: FilterLink) -> FilterLink:
        return replace(self, following=following)

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return self.following.attach_to(
            operation.add_many(self.filter.for_a(item) for item in self.fields)
        )


@dataclass(frozen=True)
class CustomFilter:
    items: Iterable[str] = field(default_factory=list)

    following: FilterLink = field(default_factory=NoFilterFilter)

    def continue_with(self, following: FilterLink) -> FilterLink:
        return replace(self, following=following)

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        return self.following.attach_to(operation.add_many(self.items))


@dataclass(frozen=True)
class IdFilter:
    fields: SqlFieldSet

    placeholder_key: PlaceHolder
    placeholder_value: PlaceHolder

    read_id: bool = False

    following: FilterLink = field(default_factory=NoFilterFilter)

    def continue_with(self, following: FilterLink) -> FilterLink:
        return replace(self, following=following)

    def attach_to(self, operation: SqlOperation) -> SqlOperation:
        id_field = self.fields.id_field

        value_expr = (
            "SCOPE_IDENTITY()"
            if self.read_id and not id_field.include_in_insert
            else self.placeholder_value.replace_with(id_field.name)
        )

        compiler = SqlOr().add(
            f"{self.placeholder_key.replace_with(id_field.name)} = {value_expr}"
        )

        if not self.read_id:
            selectable_fields = [
                selectable
                for selectable in self.fields
                if selectable.is_selectable and not selectable.is_id
            ]
            for selectable in selectable_fields:
                key_expr = self.placeholder_key.replace_with(selectable.name)
                val_expr = self.placeholder_value.replace_with(id_field.name)
                compiler.add(f"{key_expr} = {val_expr}")

        return self.following.attach_to(operation.add(compiler.compile()))


@dataclass(frozen=True, kw_only=True)
class SqlOperation(ABC):
    operands: list[str] = field(default_factory=list)

    def __len__(self) -> int:
        return len(self.operands)

    def add(self, operand: str) -> Self:
        if operand:
            self.operands.append(operand)

        return self

    def add_many(self, operands: Iterable[str]) -> Self:
        for operand in operands:
            self.add(operand)

        return self

    @abstractmethod
    def compile(self) -> str:
        pass


@dataclass(frozen=True)
class SqlOr(SqlOperation):
    def compile(self) -> str:
        match len(self.operands):
            case 0:
                return ""
            case 1:
                return self.operands[0]
            case _:
                return "(" + " OR ".join(self.operands) + ")"


@dataclass(frozen=True)
class SqlAnd(SqlOperation):
    def compile(self) -> str:
        match len(self.operands):
            case 0:
                return ""
            case 1:
                return self.operands[0]
            case _:
                return "(" + " AND ".join(self.operands) + ")"


@dataclass(frozen=True)
class SqlFilter:
    placeholder_key: PlaceHolder
    placeholder_value: PlaceHolder

    def for_a(self, sql_field: SqlField) -> str:
        return (
            SqlOr()
            .add_many(
                FilterPlaceholder(
                    key=self.placeholder_key,
                    value=self.placeholder_value,
                ).replace(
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


class PlaceHolder(ABC):
    def is_null(self, value: str) -> str:
        return self.replace_with(value) + " IS NULL"

    def is_not_null(self, value: str) -> str:
        return self.replace_with(value) + " IS NOT NULL"

    @abstractmethod
    def replace_with(self, value: str) -> str:
        pass


@dataclass(frozen=True)
class MsSqlKeyPlaceholder(PlaceHolder):
    def replace_with(self, value: str) -> str:
        return f"[{value}]"


@dataclass(frozen=True)
class MsSqlValuePlaceholder(PlaceHolder):
    def replace_with(self, value: str) -> str:
        return f"%({value})s"


@dataclass(frozen=True)
class SqliteKeyPlaceholder(PlaceHolder):
    def replace_with(self, value: str) -> str:
        return f"{value}"


@dataclass(frozen=True)
class SqliteValuePlaceholder(PlaceHolder):
    def replace_with(self, value: str) -> str:
        return f":{value}"
