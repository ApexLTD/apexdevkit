from dataclasses import dataclass
from typing import Any

import pytest

from apexdevkit.formatter import AliasFormatter, AliasMapping, DataclassFormatter
from apexdevkit.repository import Entity
from apexdevkit.repository.mssql import AutoMsSqlTable
from apexdevkit.repository.sql import SqlField, SqlTable

from .suites import SqlTableTests


@dataclass(frozen=True, kw_only=True)
class Apple(Entity):
    color: str

    parent: str | None = None


def item() -> Apple:
    return Apple(
        id="1",
        idempotency_id="some random uuid",
        color="red",
        parent="test",
    )


_FORMATTER = AliasFormatter(
    DataclassFormatter(Apple),
    alias=AliasMapping.parse(
        id="apid",
        color="clr",
        parent="pid",
        idempotency_id="uuid",
    ),
)


class TableWith:
    @staticmethod
    def no_username() -> SqlTable[Apple]:
        return (
            AutoMsSqlTable()
            .with_schema("test")
            .with_table("apples")
            .and_a(SqlField("apid").as_id())
            .and_a(SqlField("clr"))
            .build(with_a=_FORMATTER)
        )

    @staticmethod
    def parent():
        return (
            AutoMsSqlTable()
            .with_schema("test")
            .with_table("apples")
            .and_a(SqlField("apid").as_id().order_by())
            .and_a(SqlField("clr"))
            .and_a(SqlField("pid").parent("test"))
            .build(with_a=_FORMATTER)
        )

    @staticmethod
    def no_parent():
        return (
            AutoMsSqlTable()
            .with_schema("test")
            .with_table("apples")
            .and_a(SqlField("apid").as_id().order_by(descending=True))
            .and_a(SqlField("clr"))
            .and_a(SqlField("pid"))
            .and_a(SqlField("kingdom").fixed(value="fruits"))
            .and_a(SqlField("manager").fixed(value=None).filter(values=[5, 4]))
            .and_a(SqlField("created_at").derive_on_insert().read_only())
            .with_custom_filters(["pid > 5"])
            .build(with_a=_FORMATTER)
        )

    @staticmethod
    def multiple_ids():
        return (
            AutoMsSqlTable()
            .with_schema("test")
            .with_table("apples")
            .and_a(SqlField("apid").as_id().order_by())
            .and_a(SqlField("uuid").selectable())
            .and_a(SqlField("clr"))
            .build(with_a=_FORMATTER)
        )


class Test(SqlTableTests):
    @pytest.fixture(
        params=[
            (TableWith.no_username(), item()),
            (TableWith.parent(), item()),
            (TableWith.no_parent(), item()),
            (TableWith.multiple_ids(), item()),
        ],
        ids=[
            "no_username",
            "with_parent",
            "no_parent",
            "with_multiple_ids",
        ],
    )
    def config(self, request: pytest.FixtureRequest) -> tuple[SqlTable[Any], Any]:
        return request.param
