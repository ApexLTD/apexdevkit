from __future__ import annotations

from dataclasses import dataclass, field

from apexdevkit.repository.sql.placeholders import (
    AliasPlaceholder,
    PlaceHolder,
    SqlPlaceHolder,
)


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
