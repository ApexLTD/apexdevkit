from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from apexdevkit.repository import Entity


@dataclass(frozen=True, kw_only=True)
class Animal(Entity):
    name: str
    age: int

    parent: int = 0


@dataclass(frozen=True)
class Apple(Entity):
    code: str
    name: Name
    color: Color

    family: int = 0


@dataclass(frozen=True)
class Name(Entity):
    common: str
    scientific: str


class Color(Enum):
    red = "RED"
    gold = "GOLD"
    green = "GREEN"
    yellow = "YELLOW"
    magenta = "MAGENTA"
    burgundy = "BURGUNDY"
