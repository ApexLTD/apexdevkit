from dataclasses import dataclass

import pytest

from apexdevkit.formatter import DataclassFormatter
from apexdevkit.repository import Entity
from apexdevkit.repository.sql import SqlField, SqliteTableBuilder
from apexdevkit.repository.sql.sqlite import SqlTable


@dataclass(frozen=True, kw_only=True)
class Apple(Entity):
    name: str
    count: int

    parent: int | None = None


@pytest.fixture
def apple() -> Apple:
    return Apple(id="42", name="item", count=1)


TABLE = (
    SqliteTableBuilder[Apple]()
    .with_name("test")
    .with_fields(
        [
            SqlField("id").as_id().composite(),
            SqlField("name").selectable(),
            SqlField("count"),
            SqlField("parent").parent(value=0),
            SqlField("fixed").fixed(value=1),
        ]
    )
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
