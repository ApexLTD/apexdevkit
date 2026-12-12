from __future__ import annotations

from dataclasses import dataclass
from typing import Self

from apexdevkit.formatter import DataclassFormatter
from apexdevkit.repository import Entity


@dataclass(frozen=True, kw_only=True)
class Animal(Entity):
    name: str
    age: int


@dataclass(frozen=True, kw_only=True)
class Company(Entity):
    name: str
    code: str
    address: CompanyAddress

    @classmethod
    def formatter(cls) -> DataclassFormatter[Self]:
        return DataclassFormatter(cls).with_nested(address=CompanyAddress.formatter())


@dataclass(frozen=True)
class CompanyAddress(Entity):
    street: str
    city: str
    state: str
    country: str
    zip: str
