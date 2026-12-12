from __future__ import annotations

from dataclasses import dataclass, replace
from enum import Enum
from typing import TYPE_CHECKING, Any, Self

from apexdevkit.formatter import DataclassFormatter
from apexdevkit.repository import Entity

if TYPE_CHECKING:
    from collections.abc import Mapping


class Color(Enum):
    red = "RED"
    gold = "GOLD"
    green = "GREEN"
    yellow = "YELLOW"
    magenta = "MAGENTA"
    burgundy = "BURGUNDY"


@dataclass(frozen=True)
class Name(Entity):
    common: str
    scientific: str


@dataclass(frozen=True)
class Apple(Entity):
    name: Name
    color: Color

    @classmethod
    def formatter(cls) -> DataclassFormatter[Self]:
        return AppleFormatter()


class AppleFormatter:
    def load(self, source: Mapping[str, Any]) -> Apple:
        result = Apple(
            name=Name(
                common=source["name"]["common"],
                scientific=source["name"]["scientific"],
            ),
            color=Color(source["color"]),
        )

        return replace(result, id=source.get("id", result.id))

    def dump(self, target: Apple) -> Mapping[str, Any]:
        return {
            "id": target.id,
            "name": {
                "scientific": target.name.scientific,
                "common": target.name.common,
            },
            "color": target.color.value,
        }
