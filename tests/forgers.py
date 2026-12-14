from __future__ import annotations

from abc import ABC
from dataclasses import dataclass, field

from pypebbles import JsonDict
from pytest_apex import GeneralistForger, MakerOf, SpecialistForger

from tests.entities import Animal, Apple, Color, Company, CompanyAddress, Name


@dataclass(frozen=True, kw_only=True)
class ForgerOf[T](SpecialistForger[JsonDict, T], ABC):
    forge: GeneralistForger = field(default_factory=GeneralistForger)


@dataclass(frozen=True)
class AnimalForger(ForgerOf[Animal]):
    make: MakerOf[Animal] = Animal.make

    def json(self) -> JsonDict:
        return (
            JsonDict()
            .with_a(id=self.forge.uuid())
            .and_a(name=self.forge.text(length=10))
            .and_a(age=self.forge.integer(at_most=100000))
            .and_a(parent=self.forge.integer(at_most=20))
            .and_a(idempotency_id=None)
        )


@dataclass(frozen=True, kw_only=True)
class CompanyForger(ForgerOf[Company]):
    make: MakerOf[Company] = Company.make

    def json(self) -> JsonDict:
        return (
            JsonDict()
            .with_a(id=self.forge.uuid())
            .and_a(name=self.forge.company())
            .and_a(code=self.forge.faker.ein())
            .and_a(address=AddressForger().json())
        )


@dataclass(frozen=True)
class AddressForger(ForgerOf[CompanyAddress]):
    make: MakerOf[CompanyAddress] = CompanyAddress.make

    def json(self) -> JsonDict:
        return (
            JsonDict()
            .with_a(street=self.forge.faker.street_name())
            .and_a(city=self.forge.faker.city())
            .and_a(state=self.forge.faker.state())
            .and_a(country=self.forge.faker.country())
            .and_a(zip=self.forge.faker.zipcode())
        )


@dataclass(frozen=True)
class AppleForger(ForgerOf[Apple]):
    make: MakerOf[Apple] = Apple.make

    def json(self) -> JsonDict:
        return (
            JsonDict()
            .with_a(id=self.forge.uuid())
            .and_a(code=self.forge.text(length=10))
            .and_a(color=self.forge.choice(from_a=Color).value)
            .and_a(name=AppleNameForger().json())
        )


@dataclass(frozen=True)
class AppleNameForger(ForgerOf[Name]):
    make: MakerOf[Name] = Name.make

    def json(self) -> JsonDict:
        return (
            JsonDict()
            .with_a(scientific=self.forge.text(length=10))
            .and_a(common=self.forge.text(length=10))
        )
