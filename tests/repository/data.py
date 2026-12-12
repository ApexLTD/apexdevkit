from __future__ import annotations

from abc import ABC
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from typing import Any

from pypebbles import JsonDict
from pytest_apex import GeneralistForger, MakerOf, SpecialistForger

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
    def make(cls, using: Callable[[], Mapping[str, Any]]):
        return cls.load(using())

    @classmethod
    def load(cls, raw: Mapping[str, Any]):
        return cls(
            name=raw["name"],
            code=raw["code"],
            address=AddressInMemoryItem.load(raw["address"]),
        )

    @classmethod
    def fake(cls, **kwargs: Any) -> CompanyInMemoryItem:
        return replace(CompanyForger().entity(), **kwargs)


@dataclass(frozen=True)
class AddressInMemoryItem:
    street: str
    city: str
    state: str
    country: str
    zip: str

    @classmethod
    def make(cls, using: Callable[[], Mapping[str, Any]]):
        return cls.load(using())

    @classmethod
    def load(cls, raw: Mapping[str, Any]):
        return cls(
            street=raw["street"],
            city=raw["city"],
            state=raw["state"],
            country=raw["country"],
            zip=raw["zip"],
        )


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
