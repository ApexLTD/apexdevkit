from __future__ import annotations

import random
from dataclasses import dataclass, field
from functools import cached_property

from pypebbles import JsonDict
from pytest_apex import GeneralistForger, MakerOf

from tests.appler import Apple, Color, Name
from tests.forgers import ForgerOf


@dataclass(frozen=True)
class FakeResource[ItemT]:
    item_type: type[ItemT] = field()
    forge: GeneralistForger = field(default_factory=GeneralistForger)

    @cached_property
    def _raw(self) -> JsonDict:
        return {}

    def unknown_id(self) -> str:
        return self.forge.text(length=32)

    def json(self) -> JsonDict:
        return JsonDict(self._raw)

    def entity(self) -> ItemT:
        return self.item_type(**self.json())


@dataclass(frozen=True)
class FakeApple(FakeResource[Apple]):
    item_type: type[Apple] = Apple

    @cached_property
    def _raw(self) -> JsonDict:
        return (
            JsonDict()
            .with_a(id=self.forge.uuid())
            .and_a(color=random.choice(list(Color)).value)
            .and_a(name=AppleNameForger().json())
        )

    def entity(self) -> Apple:
        return Apple.load(self.json())


@dataclass(frozen=True)
class AppleNameForger(ForgerOf[Name]):
    make: MakerOf[Name] = Name.make

    def json(self) -> JsonDict:
        return (
            JsonDict()
            .with_a(scientific=self.forge.text(length=10))
            .and_a(common=self.forge.text(length=10))
        )
