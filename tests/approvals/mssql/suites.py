from typing import Any

from pytest_apex import ApprovalCase

from apexdevkit.repository.sql import SqlTable


class TableBuildingPayloadTests:
    def test_should_count(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, _ = config

        approve.json().mapping(table.count_all().payload)  # type: ignore[arg-type]

    def test_should_insert(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, item = config

        approve.json().mapping(table.insert(item).payload)  # type: ignore[arg-type]

    def test_should_select(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, item = config

        approve.json().mapping(table.select(item.id).payload)  # type: ignore[arg-type]

    def test_should_select_all(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, _ = config

        approve.json().mapping(table.select_all().payload)  # type: ignore[arg-type]

    def test_should_update(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, item = config

        approve.json().mapping(table.update(item).payload)  # type: ignore[arg-type]

    def test_should_delete(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, item = config

        approve.json().mapping(table.delete(item.id).payload)  # type: ignore[arg-type]

    def test_should_delete_all(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, _ = config

        approve.json().mapping(table.delete_all().payload)  # type: ignore[arg-type]

    def test_should_select_duplicate(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, item = config

        approve.json().mapping(table.select_duplicate(item).payload)  # type: ignore[arg-type]


class TableBuildingSqlTests:
    def test_should_count(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, _ = config

        approve.sql().compact(table.count_all().sql)

    def test_should_insert(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, item = config

        approve.sql().compact(table.insert(item).sql)

    def test_should_select(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, item = config

        approve.sql().compact(table.select(item.id).sql)

    def test_should_select_all(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, _ = config

        approve.sql().compact(table.select_all().sql)

    def test_should_update(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, item = config

        approve.sql().compact(table.update(item).sql)

    def test_should_delete(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, item = config

        approve.sql().compact(table.delete(item.id).sql)

    def test_should_delete_all(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, _ = config

        approve.sql().compact(table.delete_all().sql)

    def test_should_select_duplicate(
        self,
        approve: ApprovalCase,
        config: tuple[SqlTable[Any], Any],
    ) -> None:
        table, item = config

        approve.sql().compact(table.select_duplicate(item).sql)
