import pytest

from apexdevkit.formatter import DataclassFormatter
from apexdevkit.repository.sql import SqlField, SqlTable
from apexdevkit.repository.sqlite import AutoSqliteTable
from tests.approvals.testers import SqlTableTester

from .setup import Apple


class Test(SqlTableTester[Apple]):
    @pytest.fixture
    def table(self) -> SqlTable[Apple]:
        return (
            AutoSqliteTable()
            .with_name("test")
            .and_a(SqlField("id").as_id().composite())
            .and_a(SqlField("name").selectable())
            .and_a(SqlField("count"))
            .and_a(SqlField("parent").parent(value=0))
            .and_a(SqlField("fixed").fixed(value=1))
            .with_custom_filters(["count > 7"])
            .build(with_a=DataclassFormatter(Apple))
        )

    @pytest.fixture
    def item(self) -> Apple:
        return Apple(id="42", name="item", count=1)
