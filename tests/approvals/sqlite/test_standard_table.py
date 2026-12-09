from typing import Any
from unittest.mock import MagicMock

from apexdevkit.formatter import PreSetFormatter
from apexdevkit.repository.sql import SqlField, SqlTable
from apexdevkit.repository.sqlite import AutoSqliteTable
from tests.approvals.testers import SqlTableTester


class Test(SqlTableTester[Any]):
    def table(self) -> SqlTable[Any]:
        return (
            AutoSqliteTable()
            .with_name("test")
            .and_a(SqlField("id").as_id().composite())
            .and_a(SqlField("name").selectable())
            .and_a(SqlField("count"))
            .and_a(SqlField("parent").parent(value=0))
            .and_a(SqlField("fixed").fixed(value=1))
            .with_custom_filters(["count > 7"])
            .build(
                with_a=PreSetFormatter(
                    {
                        "id": "42",
                        "idempotency_id": None,
                        "name": "item",
                        "count": 1,
                    }
                )
            )
        )

    def item(self) -> Any:
        return MagicMock(id="42")
