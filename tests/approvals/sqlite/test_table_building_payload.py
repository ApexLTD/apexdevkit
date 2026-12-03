from pytest_apex import ApprovalCase

from apexdevkit.repository.sql.sqlite import SqlTable

from .conftest import Apple


def test_should_count(approve: ApprovalCase, table: SqlTable[Apple]) -> None:
    approve.json().mapping(table.count_all().payload)  # type: ignore[arg-type]


def test_should_insert(
    approve: ApprovalCase,
    table: SqlTable[Apple],
    apple: Apple,
) -> None:
    approve.json().mapping(table.insert(apple).payload)  # type: ignore[arg-type]


def test_should_select(
    approve: ApprovalCase,
    table: SqlTable[Apple],
    apple: Apple,
) -> None:
    approve.json().mapping(table.select(apple.id).payload)  # type: ignore[arg-type]


def test_should_select_all(
    approve: ApprovalCase,
    table: SqlTable[Apple],
) -> None:
    approve.json().mapping(table.select_all().payload)  # type: ignore[arg-type]


def test_should_update(
    approve: ApprovalCase,
    table: SqlTable[Apple],
    apple: Apple,
) -> None:
    approve.json().mapping(table.update(apple).payload)  # type: ignore[arg-type]


def test_should_delete(
    approve: ApprovalCase,
    table: SqlTable[Apple],
    apple: Apple,
) -> None:
    approve.json().mapping(table.delete(apple.id).payload)  # type: ignore[arg-type]


def test_should_delete_all(
    approve: ApprovalCase,
    table: SqlTable[Apple],
) -> None:
    approve.json().mapping(table.delete_all().payload)  # type: ignore[arg-type]


def test_should_select_duplicate(
    approve: ApprovalCase,
    table: SqlTable[Apple],
    apple: Apple,
) -> None:
    approve.json().mapping(table.select_duplicate(apple).payload)  # type: ignore[arg-type]
