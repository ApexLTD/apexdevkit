import pytest

from apexdevkit.repository.sql import SqlTable

from .setup import Apple, MsSqlTableTests, TableWith


class Test(MsSqlTableTests):
    @pytest.fixture
    def table(self) -> SqlTable[Apple]:
        return TableWith.multiple_ids()
