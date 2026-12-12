from __future__ import annotations

from dataclasses import dataclass

from apexdevkit.repository import Entity


@dataclass(frozen=True, kw_only=True)
class AppleItem(Entity):
    color: str


@dataclass(frozen=True, kw_only=True)
class SqliteTableItem(Entity):
    name: str
    count: int

    parent: int | None = None
