from __future__ import annotations

from dataclasses import dataclass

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


@dataclass(frozen=True)
class CompanyAddress(Entity):
    street: str
    city: str
    state: str
    country: str
    zip: str


@dataclass(frozen=True, kw_only=True)
class AppleItem(Entity):
    color: str
