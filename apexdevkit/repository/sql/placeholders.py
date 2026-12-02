from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Any, Protocol, Self

from apexdevkit.repository.sql import NotNone


@dataclass(frozen=True)
class SqlPlaceHolder:
    key: PlaceHolder
    value: PlaceHolder

    def preserve_key(self) -> Self:
        return replace(self, key=NoPlaceHolder())

    def filter(self, index: int) -> Self:
        return replace(self, value=FilterPlaceholder(index, inner=self.value))

    def with_condition(self, value: Any) -> PlaceHolder:
        return ConditionalPlaceholder(condition=value, placeholder=self)

    def named(self, name: str) -> PartialPlaceholder:
        return PartialPlaceholder(
            key=CompiledPlaceholder(
                raw=name,
                compiled=self.key.compile(name),
            ),
            value=self.value,
        )

    def compile(self, value: str) -> str:
        return " = ".join(
            [
                self.key.compile(value),
                self.value.compile(value),
            ]
        )


class PlaceHolder(Protocol):
    def compile(self, value: str) -> str:
        pass


class NoPlaceHolder:
    def compile(self, value: str) -> str:
        return value


@dataclass(frozen=True)
class FilterPlaceholder:
    index: int
    inner: PlaceHolder

    def __post_init__(self) -> None:
        assert self.index >= 0

    def compile(self, value: str) -> str:
        return self.inner.compile(f"{value}_filter_{self.index}")


@dataclass(frozen=True)
class ConditionalPlaceholder:
    condition: Any
    placeholder: SqlPlaceHolder

    def compile(self, value: str) -> str:
        if self.condition is None:
            return f"{value} IS NULL"

        if isinstance(self.condition, NotNone):
            return f"{value} IS NOT NULL"

        return self.placeholder.compile(value)


@dataclass(frozen=True)
class PartialPlaceholder:
    key: CompiledPlaceholder
    value: PlaceHolder

    def compile_with(self, condition: Any) -> str:
        if condition is None:
            return self.is_null()

        if isinstance(condition, NotNone):
            return self.is_not_null()

        return self.compile(self.key.raw)

    def is_null(self) -> str:
        return f"{self.key} IS NULL"

    def is_not_null(self) -> str:
        return f"{self.key} IS NOT NULL"

    def compile(self, value: str) -> str:
        return " = ".join(
            [
                str(self.key),
                self.value.compile(value),
            ]
        )


@dataclass(frozen=True)
class CompiledPlaceholder:
    raw: str
    compiled: str

    def __str__(self) -> str:
        return self.compiled


@dataclass(frozen=True)
class AliasPlaceholder:
    inner: PlaceHolder

    alias: str = ""

    def compile(self, value: str) -> str:
        return self.inner.compile(value) + f" AS {self.alias or value}"


@dataclass(frozen=True)
class MsSqlKeyPlaceholder:
    def with_alias(self, value: str = "") -> PlaceHolder:
        return AliasPlaceholder(self, value)

    def compile(self, value: str) -> str:
        return f"[{value}]"


@dataclass(frozen=True)
class MsSqlValuePlaceholder:
    def with_alias(self, value: str = "") -> PlaceHolder:
        return AliasPlaceholder(self, value)

    def compile(self, value: str) -> str:
        if value == "SCOPE_IDENTITY()":
            return value

        return f"%({value})s"


@dataclass(frozen=True)
class MsSqlPlaceholder(SqlPlaceHolder):
    key: PlaceHolder = field(default_factory=MsSqlKeyPlaceholder)
    value: PlaceHolder = field(default_factory=MsSqlValuePlaceholder)


@dataclass(frozen=True)
class SqliteKeyPlaceholder:
    def compile(self, value: str) -> str:
        return f"{value}"


@dataclass(frozen=True)
class SqliteValuePlaceholder:
    def compile(self, value: str) -> str:
        return f":{value}"


@dataclass(frozen=True)
class SqlitePlaceholder(SqlPlaceHolder):
    key: PlaceHolder = field(default_factory=SqliteKeyPlaceholder)
    value: PlaceHolder = field(default_factory=SqliteValuePlaceholder)
