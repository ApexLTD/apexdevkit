import pytest

from apexdevkit.repository.core import DatabaseCommand
from apexdevkit.repository.mssql import TableWithUser
from apexdevkit.repository.sql import SqlTable
from tests.entities import Animal
from tests.forge import Forge

Object = Animal
Subject = SqlTable[Object]


class FakeTable(SqlTable[Object]):
    def count_all(self) -> DatabaseCommand:
        return DatabaseCommand(value="Some Sql")

    def insert(self, item: Object) -> DatabaseCommand:
        _ = item

        return DatabaseCommand(value="Some Sql")

    def select(self, item_id: str) -> DatabaseCommand:
        _ = item_id

        return DatabaseCommand(value="Some Sql")

    def select_duplicate(self, item: Object) -> DatabaseCommand:
        _ = item

        return DatabaseCommand(value="Some Sql")

    def select_all(self) -> DatabaseCommand:
        return DatabaseCommand(value="Some Sql")

    def update(self, item: Object) -> DatabaseCommand:
        _ = item

        return DatabaseCommand(value="Some Sql")

    def delete(self, item_id: str) -> DatabaseCommand:
        _ = item_id

        return DatabaseCommand(value="Some Sql")

    def delete_all(self) -> DatabaseCommand:
        return DatabaseCommand(value="Some Sql")


WRAPPER = "EXECUTE AS USER = 'Blake'\nSome Sql\nREVERT"


@pytest.fixture
def table() -> Subject:
    return TableWithUser[Object](name="Blake", inner=FakeTable())


def test_should_reject_empty_username() -> None:
    with pytest.raises(ValueError, match="Username must be provided"):
        TableWithUser[Object](name="", inner=FakeTable())


def test_count_all(table: Subject) -> None:
    assert table.count_all().sql == WRAPPER


def test_insert(forge: Forge, table: Subject) -> None:
    assert table.insert(forge.animal().entity()).sql == WRAPPER


def test_select(table: Subject) -> None:
    assert table.select("1").sql == WRAPPER


def test_select_duplicate(forge: Forge, table: Subject) -> None:
    assert table.select_duplicate(forge.animal().entity()).sql == WRAPPER


def test_select_all(table: Subject) -> None:
    assert table.select_all().sql == WRAPPER


def test_update(forge: Forge, table: Subject) -> None:
    assert table.update(forge.animal().entity()).sql == WRAPPER


def test_delete(table: Subject) -> None:
    assert table.delete("1").sql == WRAPPER


def test_delete_all(table: Subject) -> None:
    assert table.delete_all().sql == WRAPPER
