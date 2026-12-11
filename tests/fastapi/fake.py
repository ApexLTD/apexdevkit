from __future__ import annotations

import random
from dataclasses import dataclass
from functools import cached_property
from typing import Any

from tests.fake import FakeResource
from tests.fastapi.sample_api import Apple, Color, AppleFormatter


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
        return AppleFormatter().load(self.json())
