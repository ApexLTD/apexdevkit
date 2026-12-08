from typing import Any

from pytest_apex import ApprovalCase

from apexdevkit.repository.sql import SqlTable


def test_should_count(
    approve: ApprovalCase,
    config: tuple[SqlTable[Any], Any],
) -> None:
    table, _ = config

    approve.sql().compact(table.count_all().sql)


def test_should_insert(
    approve: ApprovalCase,
    config: tuple[SqlTable[Any], Any],
) -> None:
    table, item = config

    approve.sql().compact(table.insert(item).sql)


def test_should_select(
    approve: ApprovalCase,
    config: tuple[SqlTable[Any], Any],
) -> None:
    table, item = config

    approve.sql().compact(table.select(item.id).sql)


def test_should_select_all(
    approve: ApprovalCase,
    config: tuple[SqlTable[Any], Any],
) -> None:
    table, _ = config

    approve.sql().compact(table.select_all().sql)


def test_should_update(
    approve: ApprovalCase,
    config: tuple[SqlTable[Any], Any],
) -> None:
    table, item = config

    approve.sql().compact(table.update(item).sql)


def test_should_delete(
    approve: ApprovalCase,
    config: tuple[SqlTable[Any], Any],
) -> None:
    table, item = config

    approve.sql().compact(table.delete(item.id).sql)


def test_should_delete_all(
    approve: ApprovalCase,
    config: tuple[SqlTable[Any], Any],
) -> None:
    table, _ = config

    approve.sql().compact(table.delete_all().sql)


def test_should_select_duplicate(
    approve: ApprovalCase,
    config: tuple[SqlTable[Any], Any],
) -> None:
    table, item = config

    approve.sql().compact(table.select_duplicate(item).sql)
