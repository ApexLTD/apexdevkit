from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, Protocol, Self

from apexdevkit.repository.sql import NotNone


@dataclass(frozen=True)
class SqlPlaceHolder:
    """Renders `key = value` for a column: the column side and the parameter side.

    `bare()` leaves names unchanged. Backends set the syntax: `[col] = %(col)s` for
    MSSQL and `col = :col` for SQLite. `filter` suffixes the parameter name with
    `_filter_<index>`, `named` fixes the key, and `with_condition` turns None and
    `NotNone` into IS NULL and IS NOT NULL.
    """

    key: PlaceHolder
    value: PlaceHolder

    @classmethod
    def bare(cls) -> Self:
        return cls(NoPlaceHolder(), NoPlaceHolder())

    def preserve_key(self) -> Self:
        return replace(self, key=NoPlaceHolder())

    def filter(self, index: int) -> Self:
        return replace(self, value=FilterPlaceHolder(index, inner=self.value))

    def with_condition(self, value: Any) -> PlaceHolder:
        return ConditionalPlaceholder(condition=value, inner=self)

    def named(self, name: str) -> Self:
        return replace(self, key=PreSetPlaceholder(self.key.compile(name)))

    def compile(self, value: str) -> str:
        return " = ".join(
            [
                self.key.compile(value),
                self.value.compile(value),
            ]
        )


class PlaceHolder(Protocol):
    """Turns a name into its SQL form."""

    def compile(self, value: str) -> str:
        pass


class NoPlaceHolder:
    """Leaves the name unchanged."""

    def compile(self, value: str) -> str:
        return value


@dataclass(frozen=True)
class PreSetPlaceholder:
    """Ignores the name and always gives the preset text."""

    value: str

    def compile(self, value: str) -> str:
        _ = value

        return self.value


@dataclass(frozen=True)
class FilterPlaceHolder:
    """Renames the parameter to `<name>_filter_<index>`."""

    index: int
    inner: PlaceHolder

    def __post_init__(self) -> None:
        assert self.index >= 0

    def compile(self, value: str) -> str:
        return self.inner.compile(f"{value}_filter_{self.index}")


@dataclass(frozen=True)
class ConditionalPlaceholder:
    """Gives IS NULL or IS NOT NULL for None or `NotNone`, else defers to `inner`."""

    condition: Any
    inner: PlaceHolder

    def compile(self, value: str) -> str:
        if self.condition is None:
            return f"{value} IS NULL"

        if isinstance(self.condition, NotNone):
            return f"{value} IS NOT NULL"

        return self.inner.compile(value)


@dataclass(frozen=True)
class AliasPlaceholder:
    """Appends `AS <alias>`; the alias defaults to the name."""

    inner: PlaceHolder

    alias: str = ""

    def compile(self, value: str) -> str:
        return self.inner.compile(value) + f" AS {self.alias or value}"
