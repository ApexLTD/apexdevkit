from __future__ import annotations

import random
from dataclasses import dataclass, field
from functools import cached_property
from typing import Any

from pypebbles import JsonDict
from pytest_apex import GeneralistForger

from tests.appler import Apple, Color


@dataclass(frozen=True)
class FakeResource[ItemT]:
    item_type: type[ItemT] = field()
    forge: GeneralistForger = field(default_factory=GeneralistForger)

    @cached_property
    def _raw(self) -> dict[str, Any]:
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
    def _raw(self) -> dict[str, Any]:
        return {
            "id": self.forge.uuid(),
            "name": {
                "scientific": self.forge.text(length=10),
                "common": self.forge.text(length=10),
            },
            "color": random.choice(list(Color)).value,
        }

    def entity(self) -> Apple:
        return Apple.load(self.json())
