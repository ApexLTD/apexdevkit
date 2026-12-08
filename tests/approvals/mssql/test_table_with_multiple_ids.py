import pytest

from apexdevkit.repository.sql import SqlTable
from tests.approvals.mssql.setup import Apple, TableWith, item
from tests.approvals.mssql.suite import SqlTableTests


class Test(SqlTableTests[Apple]):
    @pytest.fixture
    def table(self) -> SqlTable[Apple]:
        return TableWith.multiple_ids()

    @pytest.fixture
    def item(self) -> SqlTable[Apple]:
        return item()
