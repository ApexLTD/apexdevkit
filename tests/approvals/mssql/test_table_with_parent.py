import pytest

from apexdevkit.repository.mssql import AutoMsSqlTable
from apexdevkit.repository.sql import SqlField, SqlTable

from .setup import Apple, MsSqlTableTester


class Test(MsSqlTableTester):
    @pytest.fixture
    def table(self) -> SqlTable[Apple]:
        return (
            AutoMsSqlTable()
            .with_schema("test")
            .with_table("apples")
            .and_a(SqlField("apid").as_id().order_by())
            .and_a(SqlField("clr"))
            .and_a(SqlField("pid").parent("test"))
            .build(with_a=self.formatter())
        )
