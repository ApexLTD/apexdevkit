from typing import Any

from pytest_apex.testers import SqlTableTester

from apexdevkit.formatter import PreSetFormatter
from apexdevkit.repository.mssql import AutoMsSqlTable
from apexdevkit.repository.sql import SqlField, SqlTable


class Test(SqlTableTester):
    def table(self) -> SqlTable[Any]:
        return (
            AutoMsSqlTable()
            .with_schema("test")
            .with_table("apples")
            .and_a(SqlField("apid").as_id().order_by())
            .and_a(SqlField("clr"))
            .and_a(SqlField("pid").parent("test"))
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
