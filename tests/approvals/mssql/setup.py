from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import pytest

from apexdevkit.formatter import (
    AliasFormatter,
    AliasMapping,
    DataclassFormatter,
    Formatter,
)
from apexdevkit.repository import Entity
from apexdevkit.repository.sql import SqlTable

from .suite import SqlTableTests


@dataclass(frozen=True, kw_only=True)
class Apple(Entity):
    color: str

    parent: str | None = None


class MsSqlTableTests(SqlTableTests[Apple]):
    def formatter(self) -> Formatter[Mapping[str, Any], Apple]:
        return AliasFormatter(
            DataclassFormatter(Apple),
            alias=AliasMapping.parse(
                id="apid",
                color="clr",
                parent="pid",
                idempotency_id="uuid",
            ),
        )

    @pytest.fixture
    def item(self) -> SqlTable[Apple]:
        return Apple(
            id="1",
            idempotency_id="some random uuid",
            color="red",
            parent="test",
        )
