from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING, Any

from tests.appler import Apple, Color, Name

if TYPE_CHECKING:
    from collections.abc import Mapping


class AppleFormatter:
    def load(self, source: Mapping[str, Any]) -> Apple:
        result = Apple(
            name=Name(
                common=source["name"]["common"],
                scientific=source["name"]["scientific"],
            ),
            color=Color(source["color"]),
        )

        return replace(result, id=source.get("id", result.id))

    def dump(self, target: Apple) -> Mapping[str, Any]:
        return {
            "id": target.id,
            "name": {
                "scientific": target.name.scientific,
                "common": target.name.common,
            },
            "color": target.color.value,
        }
