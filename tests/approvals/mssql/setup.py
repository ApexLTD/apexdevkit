from abc import ABC
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from apexdevkit.formatter import (
    AliasFormatter,
    AliasMapping,
    DataclassFormatter,
    Formatter,
)
from apexdevkit.repository import Entity
from tests.approvals.testers import SqlTableTester


@dataclass(frozen=True, kw_only=True)
class Apple(Entity):
    color: str

    parent: str | None = None


class MsSqlTableTester(SqlTableTester[Apple], ABC):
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

    def item(self) -> Apple:
        return Apple(
            id="1",
            idempotency_id="some random uuid",
            color="red",
            parent="test",
        )
