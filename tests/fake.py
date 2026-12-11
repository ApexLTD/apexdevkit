from __future__ import annotations

from dataclasses import dataclass, field
from functools import cached_property
from typing import Any

from pypebbles import JsonDict
from pytest_apex import GeneralistForger


@dataclass(frozen=True)
class Fake(GeneralistForger):
    pass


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
