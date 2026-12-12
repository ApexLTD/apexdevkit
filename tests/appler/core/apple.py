from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from apexdevkit.repository import Entity


@dataclass(frozen=True)
class Name(Entity):
    common: str
    scientific: str


@dataclass(frozen=True)
class Apple(Entity):
    name: Name
    color: Color


class Color(Enum):
    red = "RED"
    gold = "GOLD"
    green = "GREEN"
    yellow = "YELLOW"
    magenta = "MAGENTA"
    burgundy = "BURGUNDY"
