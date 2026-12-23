from dataclasses import dataclass
from typing import Any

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


@dataclass(frozen=True)
class FakeTableWithPayload(FakeTable):
    payload: Any

    def select_all(self) -> DatabaseCommand:
        return DatabaseCommand(value="Some Sql", payload=self.payload)


WRAPPER = "EXECUTE AS USER = %(execute_as_user)s\nSome Sql\nREVERT"


@pytest.fixture
def table() -> Subject:
    return TableWithUser[Object](name="Blake", inner=FakeTable())


def test_should_reject_empty_username() -> None:
    with pytest.raises(ValueError, match="Username must be provided"):
        TableWithUser[Object](name="", inner=FakeTable())


@pytest.mark.parametrize("name", ["Blake", "O'Blake"])
def test_should_pass_username_as_parameter(name: str) -> None:
    command = TableWithUser[Object](name=name, inner=FakeTable()).select_all()

    assert command.sql == WRAPPER
    assert command.payload == {"execute_as_user": name}


def test_should_keep_payload() -> None:
    payload = {"id": "1"}
    inner = FakeTableWithPayload(payload)

    command = TableWithUser[Object](name="Blake", inner=inner).select_all()

    assert command.payload == {"id": "1", "execute_as_user": "Blake"}
    assert payload == {"id": "1"}


def test_should_reject_reserved_payload_key() -> None:
    inner = FakeTableWithPayload({"execute_as_user": "Drake"})

    with pytest.raises(ValueError, match="'execute_as_user' is reserved"):
        TableWithUser[Object](name="Blake", inner=inner).select_all()


def test_should_reject_payload_without_keys() -> None:
    inner = FakeTableWithPayload(["1"])

    with pytest.raises(TypeError, match="must be a mapping"):
        TableWithUser[Object](name="Blake", inner=inner).select_all()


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
