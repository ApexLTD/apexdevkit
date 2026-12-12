from __future__ import annotations

from abc import ABC
from dataclasses import dataclass, field
from typing import Self

from pypebbles import JsonDict
from pytest_apex import GeneralistForger, MakerOf, SpecialistForger

from apexdevkit.formatter import DataclassFormatter
from apexdevkit.repository import Entity


@dataclass(frozen=True, kw_only=True)
class AppleItem(Entity):
    color: str


@dataclass(frozen=True, kw_only=True)
class CompanyInMemoryItem(Entity):
    name: str
    code: str
    address: AddressInMemoryItem

    @classmethod
    def formatter(cls) -> DataclassFormatter[Self]:
        return DataclassFormatter(cls).with_nested(
            address=AddressInMemoryItem.formatter()
        )


@dataclass(frozen=True)
class AddressInMemoryItem(Entity):
    street: str
    city: str
    state: str
    country: str
    zip: str


@dataclass(frozen=True, kw_only=True)
class ForgerOf[T](SpecialistForger[JsonDict, T], ABC):
    forge: GeneralistForger = field(default_factory=GeneralistForger)


@dataclass(frozen=True, kw_only=True)
class CompanyForger(ForgerOf[CompanyInMemoryItem]):
    make: MakerOf[CompanyInMemoryItem] = CompanyInMemoryItem.make

    def json(self) -> JsonDict:
        return (
            JsonDict()
            .with_a(id=self.forge.uuid())
            .and_a(name=self.forge.company())
            .and_a(code=self.forge.faker.ein())
            .and_a(address=AddressForger().json())
        )


@dataclass(frozen=True)
class AddressForger(ForgerOf[AddressInMemoryItem]):
    make: MakerOf[AddressInMemoryItem] = AddressInMemoryItem.make

    def json(self) -> JsonDict:
        return (
            JsonDict()
            .with_a(street=self.forge.faker.street_name())
            .and_a(city=self.forge.faker.city())
            .and_a(state=self.forge.faker.state())
            .and_a(country=self.forge.faker.country())
            .and_a(zip=self.forge.faker.zipcode())
        )


@dataclass(frozen=True, kw_only=True)
class SqliteTableItem(Entity):
    name: str
    count: int

    parent: int | None = None
