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
