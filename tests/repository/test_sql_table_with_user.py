import pytest

from apexdevkit.repository.core import DatabaseCommand
from apexdevkit.repository.mssql import TableWithUser
from apexdevkit.repository.sql import SqlTable
from tests.entities import AppleItem


class FakeTable(SqlTable[AppleItem]):
    def count_all(self) -> DatabaseCommand:
        return DatabaseCommand(value="Some Sql")

    def insert(self, item: AppleItem) -> DatabaseCommand:
        _ = item

        return DatabaseCommand(value="Some Sql")

    def select(self, item_id: str) -> DatabaseCommand:
        _ = item_id

        return DatabaseCommand(value="Some Sql")

    def select_duplicate(self, item: AppleItem) -> DatabaseCommand:
        _ = item

        return DatabaseCommand(value="Some Sql")

    def select_all(self) -> DatabaseCommand:
        return DatabaseCommand(value="Some Sql")

    def update(self, item: AppleItem) -> DatabaseCommand:
        _ = item

        return DatabaseCommand(value="Some Sql")

    def delete(self, item_id: str) -> DatabaseCommand:
        _ = item_id

        return DatabaseCommand(value="Some Sql")

    def delete_all(self) -> DatabaseCommand:
        return DatabaseCommand(value="Some Sql")


WRAPPER = "EXECUTE AS USER = 'Blake'\nSome Sql\nREVERT"


@pytest.fixture
def table() -> SqlTable[AppleItem]:
    return TableWithUser[AppleItem](name="Blake", inner=FakeTable())


def test_count_all(table: SqlTable[AppleItem]) -> None:
    assert table.count_all().sql == WRAPPER


def test_insert(table: SqlTable[AppleItem]) -> None:
    assert table.insert(AppleItem(id="1", color="red")).sql == WRAPPER


def test_select(table: SqlTable[AppleItem]) -> None:
    assert table.select("1").sql == WRAPPER


def test_select_duplicate(table: SqlTable[AppleItem]) -> None:
    assert table.select_duplicate(AppleItem(id="1", color="red")).sql == WRAPPER


def test_select_all(table: SqlTable[AppleItem]) -> None:
    assert table.select_all().sql == WRAPPER


def test_update(table: SqlTable[AppleItem]) -> None:
    assert table.update(AppleItem(id="1", color="red")).sql == WRAPPER


def test_delete(table: SqlTable[AppleItem]) -> None:
    assert table.delete("1").sql == WRAPPER


def test_delete_all(table: SqlTable[AppleItem]) -> None:
    assert table.delete_all().sql == WRAPPER
