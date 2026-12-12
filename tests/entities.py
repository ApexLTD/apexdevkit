from __future__ import annotations

from dataclasses import dataclass

from apexdevkit.repository import Entity


@dataclass(frozen=True, kw_only=True)
class Animal(Entity):
    name: str
    age: int
