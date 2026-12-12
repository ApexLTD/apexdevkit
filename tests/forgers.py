from __future__ import annotations

from abc import ABC
from dataclasses import dataclass, field

from pypebbles import JsonDict
from pytest_apex import GeneralistForger, MakerOf, SpecialistForger

from tests.entities import Animal


@dataclass(frozen=True, kw_only=True)
class ForgerOf[T](SpecialistForger[JsonDict, T], ABC):
    forge: GeneralistForger = field(default_factory=GeneralistForger)


@dataclass(frozen=True)
class FakeAnimal(ForgerOf[Animal]):
    make: MakerOf[Animal] = Animal.make

    def json(self) -> JsonDict:
        return (
            JsonDict()
            .with_a(id=self.forge.uuid())
            .and_a(name=self.forge.text(length=10))
            .and_a(age=self.forge.integer(at_most=100000))
            .and_a(idempotency_id=None)
        )
