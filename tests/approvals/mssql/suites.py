from typing import Any

import pytest
from pytest_apex import ApprovalCase

from apexdevkit.repository.sql import SqlTable


class TableBuildingPayloadTests[T]:
    @pytest.fixture
    def table(self, config: tuple[SqlTable[Any], Any]) -> SqlTable[T]:
        return config[0]

    @pytest.fixture
    def item(self, config: tuple[SqlTable[Any], Any]) -> T:
        return config[1]

    def test_count_payload(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
    ) -> None:
        approve.json().mapping(table.count_all().payload)  # type: ignore[arg-type]

    def test_insert_payload(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
        item: T,
    ) -> None:
        approve.json().mapping(table.insert(item).payload)  # type: ignore[arg-type]

    def test_select_payload(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
        item: T,
    ) -> None:
        approve.json().mapping(table.select(item.id).payload)  # type: ignore[arg-type]

    def test_select_all_payload(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
    ) -> None:
        approve.json().mapping(table.select_all().payload)  # type: ignore[arg-type]

    def test_update_payload(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
        item: T,
    ) -> None:
        approve.json().mapping(table.update(item).payload)  # type: ignore[arg-type]

    def test_delete_payload(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
        item: T,
    ) -> None:
        approve.json().mapping(table.delete(item.id).payload)  # type: ignore[arg-type]

    def test_delete_all_payload(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
    ) -> None:
        approve.json().mapping(table.delete_all().payload)  # type: ignore[arg-type]

    def test_select_duplicate_payload(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
        item: T,
    ) -> None:
        approve.json().mapping(table.select_duplicate(item).payload)  # type: ignore[arg-type]


class TableBuildingSqlTests[T]:
    @pytest.fixture
    def table(self, config: tuple[SqlTable[Any], Any]) -> SqlTable[T]:
        return config[0]

    @pytest.fixture
    def item(self, config: tuple[SqlTable[Any], Any]) -> T:
        return config[1]

    def test_should_count(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
    ) -> None:
        approve.sql().compact(table.count_all().sql)

    def test_should_insert(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
        item: T,
    ) -> None:
        approve.sql().compact(table.insert(item).sql)

    def test_should_select(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
        item: T,
    ) -> None:
        approve.sql().compact(table.select(item.id).sql)

    def test_should_select_all(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
    ) -> None:
        approve.sql().compact(table.select_all().sql)

    def test_should_update(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
        item: T,
    ) -> None:
        approve.sql().compact(table.update(item).sql)

    def test_should_delete(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
        item: T,
    ) -> None:
        approve.sql().compact(table.delete(item.id).sql)

    def test_should_delete_all(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
    ) -> None:
        approve.sql().compact(table.delete_all().sql)

    def test_should_select_duplicate(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
        item: T,
    ) -> None:
        approve.sql().compact(table.select_duplicate(item).sql)
