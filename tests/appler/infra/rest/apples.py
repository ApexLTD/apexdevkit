from __future__ import annotations

from pypebbles import JsonDict

from apexdevkit.fastapi.schema import SchemaFields


class AppleFields(SchemaFields):
    def readable(self) -> JsonDict:
        return (
            JsonDict()
            .with_a(id=str)
            .and_a(code=str)
            .and_a(name=JsonDict().with_a(common=str).and_a(scientific=str))
            .and_a(color=str)
        )

    def editable(self) -> JsonDict:
        return self.readable().select("name")
