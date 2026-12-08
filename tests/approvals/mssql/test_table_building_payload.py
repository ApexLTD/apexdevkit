from typing import Any

from pytest_apex import ApprovalCase

from apexdevkit.repository.sql import SqlTable


def test_should_count(approve: ApprovalCase, config: tuple[SqlTable[Any], Any]) -> None:
    table, _ = config

    approve.json().mapping(table.count_all().payload)  # type: ignore[arg-type]


def test_should_insert(
    approve: ApprovalCase,
    config: tuple[SqlTable[Any], Any],
) -> None:
    table, item = config

    approve.json().mapping(table.insert(item).payload)  # type: ignore[arg-type]


def test_should_select(
    approve: ApprovalCase,
    config: tuple[SqlTable[Any], Any],
) -> None:
    table, item = config

    approve.json().mapping(table.select(item.id).payload)  # type: ignore[arg-type]


def test_should_select_all(
    approve: ApprovalCase,
    config: tuple[SqlTable[Any], Any],
) -> None:
    table, _ = config

    approve.json().mapping(table.select_all().payload)  # type: ignore[arg-type]


def test_should_update(
    approve: ApprovalCase,
    config: tuple[SqlTable[Any], Any],
) -> None:
    table, item = config

    approve.json().mapping(table.update(item).payload)  # type: ignore[arg-type]


def test_should_delete(
    approve: ApprovalCase,
    config: tuple[SqlTable[Any], Any],
) -> None:
    table, item = config

    approve.json().mapping(table.delete(item.id).payload)  # type: ignore[arg-type]


def test_should_delete_all(
    approve: ApprovalCase,
    config: tuple[SqlTable[Any], Any],
) -> None:
    table, _ = config

    approve.json().mapping(table.delete_all().payload)  # type: ignore[arg-type]


def test_should_select_duplicate(
    approve: ApprovalCase,
    config: tuple[SqlTable[Any], Any],
) -> None:
    table, item = config

    approve.json().mapping(table.select_duplicate(item).payload)  # type: ignore[arg-type]
