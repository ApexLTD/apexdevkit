from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

from apexdevkit.formatter import DataclassFormatter
from apexdevkit.repository import Entity


@dataclass(frozen=True, kw_only=True)
class Animal(Entity):
    name: str
    age: int

    @classmethod
    def make(cls, using: Callable[[], Mapping[str, Any]]):
        return cls.load(using())

    @classmethod
    def load(cls, raw: Mapping[str, Any]) -> Animal:
        return cls.Formatter().load(raw)

    @dataclass
    class Formatter(DataclassFormatter["Animal"]):
        resource: type[Animal] = field(default_factory=lambda: Animal)
