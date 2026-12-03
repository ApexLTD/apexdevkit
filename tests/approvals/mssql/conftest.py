from dataclasses import dataclass

import pytest

from apexdevkit.formatter import AliasFormatter, AliasMapping, DataclassFormatter
from apexdevkit.repository import Entity
from apexdevkit.repository.sql import MsSqlTableBuilder, SqlField, SqlTable
from apexdevkit.repository.sql.mssql import TableWithUser


@dataclass(frozen=True, kw_only=True)
class Apple(Entity):
    color: str

    parent: str | None = None


@pytest.fixture
def apple() -> Apple:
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
TABLE_WITHOUT_PARENT = (
    MsSqlTableBuilder[Apple]()
    .with_schema("test")
    .with_table("apples")
    .with_a(sql_field=SqlField("apid").as_id().order_by(descending=True))
    .and_a(sql_field=SqlField("clr"))
    .and_a(sql_field=SqlField("pid"))
    .and_a(sql_field=SqlField("kingdom").fixed(value="fruits"))
    .and_a(sql_field=SqlField("manager").fixed(value=None).filter(values=[5, 4]))
    .and_a(sql_field=SqlField("created_at").derive_on_insert().read_only())
    .with_custom_filters(["pid > 5"])
    .build(with_a=_FORMATTER)
)
TABLE_WITH_PARENT = (
    MsSqlTableBuilder[Apple]()
    .with_schema("test")
    .with_table("apples")
    .with_a(sql_field=SqlField("apid").as_id().order_by())
    .with_a(sql_field=SqlField("clr"))
    .with_a(sql_field=SqlField("pid").parent("test"))
    .build(with_a=_FORMATTER)
)
TABLE_WITHOUT_USERNAME = (
    MsSqlTableBuilder[Apple]()
    .with_schema("test")
    .with_table("apples")
    .with_a(sql_field=SqlField("apid").as_id())
    .with_a(sql_field=SqlField("clr"))
    .build(with_a=_FORMATTER)
)
TABLE_WITH_MULTIPLE_IDS = (
    MsSqlTableBuilder[Apple]()
    .with_schema("test")
    .with_table("apples")
    .with_a(sql_field=SqlField("apid").as_id().order_by())
    .with_a(sql_field=SqlField("uuid").selectable())
    .with_a(sql_field=SqlField("clr"))
    .build(with_a=_FORMATTER)
)


@pytest.fixture(
    params=[
        "with_username",
        "no_username",
        "with_parent",
        "no_parent",
        "with_multiple_ids",
    ]
)
def table(request: pytest.FixtureRequest) -> SqlTable[Apple]:
    match request.param:
        case "no_username":
            return TABLE_WITHOUT_USERNAME
        case "with_username":
            return TableWithUser[Apple](name="test", inner=TABLE_WITHOUT_USERNAME)
        case "with_parent":
            return TABLE_WITH_PARENT
        case "no_parent":
            return TABLE_WITHOUT_PARENT
        case "with_multiple_ids":
            return TABLE_WITH_MULTIPLE_IDS
        case _ as kind:
            raise RuntimeError(f"Unknown table type: {kind}")
