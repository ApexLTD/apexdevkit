from collections.abc import Callable

import pytest
from pytest_apex import ApprovalCase

from apexdevkit.repository import DatabaseCommand
from apexdevkit.repository.sql import SqlTable

DBCommandVerifier = Callable[[DatabaseCommand], None]


class SqlTableTester[T]:
    @pytest.fixture
    def table(self) -> SqlTable[T]:
        raise NotImplementedError

    @pytest.fixture
    def item(self) -> T:
        raise NotImplementedError

    @pytest.fixture
    def verify(self, approve: ApprovalCase) -> DBCommandVerifier:
        def _(command: DatabaseCommand) -> None:
            approve.sql().compact(command.sql)
            approve.json().mapping(command.payload)  # type: ignore[arg-type]

        return _

    def test_should_count(
        self,
        verify: DBCommandVerifier,
        table: SqlTable[T],
    ) -> None:
        verify(table.count_all())

    def test_should_insert(
        self,
        verify: DBCommandVerifier,
        table: SqlTable[T],
        item: T,
    ) -> None:
        verify(table.insert(item))

    def test_should_select(
        self,
        verify: DBCommandVerifier,
        table: SqlTable[T],
        item: T,
    ) -> None:
        assert hasattr(item, "id")
        verify(table.select(item.id))

    def test_should_select_all(
        self,
        verify: DBCommandVerifier,
        table: SqlTable[T],
    ) -> None:
        verify(table.select_all())

    def test_should_update(
        self,
        verify: DBCommandVerifier,
        table: SqlTable[T],
        item: T,
    ) -> None:
        verify(table.update(item))

    def test_should_delete(
        self,
        verify: DBCommandVerifier,
        table: SqlTable[T],
        item: T,
    ) -> None:
        assert hasattr(item, "id")
        verify(table.delete(item.id))

    def test_should_delete_all(
        self,
        verify: DBCommandVerifier,
        table: SqlTable[T],
    ) -> None:
        verify(table.delete_all())

    def test_should_select_duplicate(
        self,
        verify: DBCommandVerifier,
        table: SqlTable[T],
        item: T,
    ) -> None:
        verify(table.select_duplicate(item))
