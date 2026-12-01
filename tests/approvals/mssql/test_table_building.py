from pytest_apex import ApprovalCase

from apexdevkit.repository.sql.mssql import SqlTable

from .conftest import Apple


def test_should_count(approve: ApprovalCase, table: SqlTable[Apple]) -> None:
    approve.sql().compact(str(table.count_all()))


def test_should_insert(
    approve: ApprovalCase,
    table: SqlTable[Apple],
    apple: Apple,
) -> None:
    approve.sql().compact(str(table.insert(apple)))


def test_should_select(
    approve: ApprovalCase,
    table: SqlTable[Apple],
    apple: Apple,
) -> None:
    approve.sql().compact(str(table.select(apple.id)))


def test_should_select_all(
    approve: ApprovalCase,
    table: SqlTable[Apple],
) -> None:
    approve.sql().compact(str(table.select_all()))


def test_should_update(
    approve: ApprovalCase,
    table: SqlTable[Apple],
    apple: Apple,
) -> None:
    approve.sql().compact(str(table.update(apple)))


def test_should_delete(
    approve: ApprovalCase,
    table: SqlTable[Apple],
    apple: Apple,
) -> None:
    approve.sql().compact(str(table.delete(apple.id)))


def test_should_delete_all(
    approve: ApprovalCase,
    table: SqlTable[Apple],
) -> None:
    approve.sql().compact(str(table.delete_all()))
