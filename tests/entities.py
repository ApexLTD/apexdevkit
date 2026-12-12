from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any, Self

from apexdevkit.formatter import DataclassFormatter
from apexdevkit.repository import Entity


@dataclass(frozen=True, kw_only=True)
class Animal(Entity):
    name: str
    age: int

    @classmethod
    def make(cls, using: Callable[[], Mapping[str, Any]]) -> Animal:
        return cls.load(using())

    @classmethod
    def load(cls, raw: Mapping[str, Any]) -> Animal:
        return cls.formatter().load(raw)

    @classmethod
    def formatter(cls) -> DataclassFormatter[Self]:
        return DataclassFormatter(cls)
