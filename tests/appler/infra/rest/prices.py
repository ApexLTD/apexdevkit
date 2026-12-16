from __future__ import annotations

from pypebbles import JsonDict

from apexdevkit.fastapi.schema import SchemaFields


class PriceFields(SchemaFields):
    def readable(self) -> JsonDict:
        return JsonDict().with_a(id=str).and_a(value=int)

    def queryable(self) -> JsonDict:
        return JsonDict().with_a(value=int)
