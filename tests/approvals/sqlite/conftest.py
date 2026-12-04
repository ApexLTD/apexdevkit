from dataclasses import dataclass

import pytest

from apexdevkit.formatter import DataclassFormatter
from apexdevkit.repository import Entity
from apexdevkit.repository.sql import SqlField, SqlTable
from apexdevkit.repository.sqlite import AutoSqliteTable


@dataclass(frozen=True, kw_only=True)
class Apple(Entity):
    name: str
    count: int

    parent: int | None = None


@pytest.fixture
def apple() -> Apple:
    return Apple(id="42", name="item", count=1)


TABLE = (
    AutoSqliteTable.Builder[Apple]()
    .with_name("test")
    .and_a(SqlField("id").as_id().composite())
    .and_a(SqlField("name").selectable())
    .and_a(SqlField("count"))
    .and_a(SqlField("parent").parent(value=0))
    .and_a(SqlField("fixed").fixed(value=1))
    .with_custom_filters(["count > 7"])
    .build(with_a=DataclassFormatter(Apple))
)


@pytest.fixture(
    params=[
        "standard",
    ]
)
def table(request: pytest.FixtureRequest) -> SqlTable[Apple]:
    match request.param:
        case "standard":
            return TABLE
        case _ as kind:
            raise RuntimeError(f"Unknown table type: {kind}")
