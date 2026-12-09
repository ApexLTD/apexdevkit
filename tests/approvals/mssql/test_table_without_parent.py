from typing import Any

from apexdevkit.formatter import PreSetFormatter
from apexdevkit.repository.mssql import AutoMsSqlTable
from apexdevkit.repository.sql import SqlField, SqlTable
from tests.approvals.testers import SqlTableTester


class Test(SqlTableTester[Any]):
    def table(self) -> SqlTable[Any]:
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
            .build(
                with_a=PreSetFormatter(
                    {
                        "apid": "1",
                        "uuid": "some random uuid",
                        "clr": "red",
                        "pid": "test",
                    }
                )
            )
        )
