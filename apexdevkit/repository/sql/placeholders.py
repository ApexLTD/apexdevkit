from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field, replace
from typing import Any, Self

from apexdevkit.repository.sql import NotNone


class PlaceHolder(ABC):
    def is_null(self, value: str) -> str:
        return self.replace_with(value) + " IS NULL"

    def is_not_null(self, value: str) -> str:
        return self.replace_with(value) + " IS NOT NULL"

    @abstractmethod
    def replace_with(self, value: str) -> str:
        pass


class NoPlaceHolder(PlaceHolder):
    def replace_with(self, value: str) -> str:
        return value


@dataclass(frozen=True)
class MsSqlKeyPlaceholder(PlaceHolder):
    def with_alias(self, value: str = "") -> PlaceHolder:
        return AliasPlaceholder(self, value)

    def replace_with(self, value: str) -> str:
        return f"[{value}]"


@dataclass(frozen=True)
class MsSqlValuePlaceholder(PlaceHolder):
    def with_alias(self, value: str = "") -> PlaceHolder:
        return AliasPlaceholder(self, value)

    def replace_with(self, value: str) -> str:
        if value == "SCOPE_IDENTITY()":
            return value

        return f"%({value})s"


@dataclass(frozen=True)
class AliasPlaceholder(PlaceHolder):
    inner: PlaceHolder

    alias: str = ""

    def replace_with(self, value: str) -> str:
        return self.inner.replace_with(value) + f" AS {self.alias or value}"


@dataclass(frozen=True)
class SqliteKeyPlaceholder(PlaceHolder):
    def replace_with(self, value: str) -> str:
        return f"{value}"


@dataclass(frozen=True)
class SqliteValuePlaceholder(PlaceHolder):
    def replace_with(self, value: str) -> str:
        return f":{value}"


@dataclass(frozen=True)
class KVPlaceHolder:
    key: PlaceHolder = field(default_factory=NoPlaceHolder)
    value: PlaceHolder = field(default_factory=NoPlaceHolder)

    def filter(self, index: int | None = None) -> FilterPlaceHolder:
        if index is None:
            return FilterPlaceHolder(key=self.key, value=self.value)

        return FilterPlaceHolder(
            key=self.key,
            value=_FilterPlaceholder(index, inner=self.value),
        )

    def preserve_key(self) -> Self:
        return replace(self, key=NoPlaceHolder())

    def replace_key(self, value: str) -> Self:
        return self.key.replace_with(value)

    def compile(self, name: str, value: str) -> str:
        return " = ".join(
            [
                self.key.replace_with(name),
                self.value.replace_with(value),
            ]
        )


@dataclass(frozen=True)
class FilterPlaceHolder:
    key: PlaceHolder
    value: PlaceHolder

    def named(self, name: str) -> PartialPlaceholder:
        return PartialPlaceholder(
            key=CompiledPlaceholder(
                raw=name,
                compiled=self.key.replace_with(name),
            ),
            value=self.value,
        )

    def replace(self, key: str, value: Any) -> str:
        if value is None:
            return self.key.is_null(key)

        if isinstance(value, NotNone):
            return self.key.is_not_null(key)

        return " = ".join(
            [
                self.key.replace_with(key),
                self.value.replace_with(key),
            ]
        )


@dataclass(frozen=True)
class PartialPlaceholder:
    key: CompiledPlaceholder
    value: PlaceHolder

    def is_null(self) -> str:
        return f"{self.key} IS NULL"

    def is_not_null(self) -> str:
        return f"{self.key} IS NOT NULL"

    def compile(self, value: str) -> str:
        return " = ".join(
            [
                str(self.key),
                self.value.replace_with(value),
            ]
        )

    def compile_with(self, condition: Any) -> str:
        if condition is None:
            return self.is_null()

        if isinstance(condition, NotNone):
            return self.is_not_null()

        return self.compile(self.key.raw)


@dataclass(frozen=True)
class CompiledPlaceholder:
    raw: str
    compiled: str

    def __str__(self) -> str:
        return self.compiled


@dataclass(frozen=True)
class _FilterPlaceholder(PlaceHolder):
    index: int
    inner: PlaceHolder

    def __post_init__(self) -> None:
        assert self.index >= 0

    def replace_with(self, value: str) -> str:
        return self.inner.replace_with(f"{value}_filter_{self.index}")


@dataclass(frozen=True)
class MsSqlPlaceholder(KVPlaceHolder):
    key: PlaceHolder = field(default_factory=MsSqlKeyPlaceholder)
    value: PlaceHolder = field(default_factory=MsSqlValuePlaceholder)


@dataclass(frozen=True)
class SqlitePlaceholder(KVPlaceHolder):
    key: PlaceHolder = field(default_factory=SqliteKeyPlaceholder)
    value: PlaceHolder = field(default_factory=SqliteValuePlaceholder)
