from pytest_apex import ApprovalCase

from apexdevkit.repository.sql.mssql import SqlTable

from .conftest import Apple


def test_should_count(approve: ApprovalCase, table: SqlTable[Apple]) -> None:
    approve.sql().compact(table.count_all().sql)


def test_should_insert(
    approve: ApprovalCase,
    table: SqlTable[Apple],
    apple: Apple,
) -> None:
    approve.sql().compact(table.insert(apple).sql)


def test_should_select(
    approve: ApprovalCase,
    table: SqlTable[Apple],
    apple: Apple,
) -> None:
    approve.sql().compact(table.select(apple.id).sql)


def test_should_select_all(
    approve: ApprovalCase,
    table: SqlTable[Apple],
) -> None:
    approve.sql().compact(table.select_all().sql)


def test_should_update(
    approve: ApprovalCase,
    table: SqlTable[Apple],
    apple: Apple,
) -> None:
    approve.sql().compact(table.update(apple).sql)


def test_should_delete(
    approve: ApprovalCase,
    table: SqlTable[Apple],
    apple: Apple,
) -> None:
    approve.sql().compact(table.delete(apple.id).sql)


def test_should_delete_all(
    approve: ApprovalCase,
    table: SqlTable[Apple],
) -> None:
    approve.sql().compact(table.delete_all().sql)


def test_should_select_duplicate(
    approve: ApprovalCase,
    table: SqlTable[Apple],
    apple: Apple,
) -> None:
    approve.sql().compact(table.select_duplicate(apple).sql)
