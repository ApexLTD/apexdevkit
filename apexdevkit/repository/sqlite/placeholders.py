from __future__ import annotations

from dataclasses import dataclass, field

from apexdevkit.repository.sql.placeholders import PlaceHolder, SqlPlaceHolder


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
