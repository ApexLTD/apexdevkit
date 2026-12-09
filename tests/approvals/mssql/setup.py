from abc import ABC
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from apexdevkit.formatter import Formatter
from apexdevkit.repository import Entity
from tests.approvals.testers import SqlTableTester


@dataclass(frozen=True, kw_only=True)
class Apple(Entity):
    color: str

    parent: str | None = None


class PreSetFormatter(Formatter[Mapping[str, Any], Apple]):
    def load(self, source: Mapping[str, Any]) -> Apple:
        return Apple(
            id="1",
            idempotency_id="some random uuid",
            color="red",
            parent="test",
        )

    def dump(self, target: Apple) -> Mapping[str, Any]:
        return {
            "apid": "1",
            "uuid": "some random uuid",
            "clr": "red",
            "pid": "test",
        }


class MsSqlTableTester(SqlTableTester[Apple], ABC):
    def formatter(self) -> Formatter[Mapping[str, Any], Apple]:
        return PreSetFormatter()

    def item(self) -> Apple:
        return Apple(
            id="1",
            idempotency_id="some random uuid",
            color="red",
            parent="test",
        )
