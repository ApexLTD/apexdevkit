from __future__ import annotations

import random
from dataclasses import dataclass

from pypebbles import JsonDict
from pytest_apex import MakerOf

from tests.appler import Apple, Color, Name
from tests.forgers import ForgerOf


@dataclass(frozen=True)
class AppleForger(ForgerOf[Apple]):
    make: MakerOf[Apple] = Apple.make

    def json(self) -> JsonDict:
        return (
            JsonDict()
            .with_a(id=self.forge.uuid())
            .and_a(color=random.choice(list(Color)).value)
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
