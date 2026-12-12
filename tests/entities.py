from __future__ import annotations

from dataclasses import dataclass

from apexdevkit.repository import Entity


@dataclass(frozen=True, kw_only=True)
class Animal(Entity):
    name: str
    age: int

    parent: int = 0


@dataclass(frozen=True, kw_only=True)
class Company(Entity):
    name: str
    code: str
    address: CompanyAddress


@dataclass(frozen=True)
class CompanyAddress(Entity):
    street: str
    city: str
    state: str
    country: str
    zip: str
