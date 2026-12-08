import pytest
from pytest_apex import ApprovalCase

from apexdevkit.repository.sql import SqlTable


class SqlTableTester[T]:
    @pytest.fixture
    def table(self) -> SqlTable[T]:
        raise NotImplementedError

    @pytest.fixture
    def item(self) -> T:
        raise NotImplementedError

    def test_should_count(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
    ) -> None:
        # When
        command = table.count_all()

        # Then
        approve.sql().compact(command.sql)
        approve.json().mapping(command.payload)  # type: ignore[arg-type]

    def test_should_insert(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
        item: T,
    ) -> None:
        # When
        command = table.insert(item)

        # Then
        approve.sql().compact(command.sql)
        approve.json().mapping(command.payload)  # type: ignore[arg-type]

    def test_should_select(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
        item: T,
    ) -> None:
        # Given
        assert hasattr(item, "id")

        # When
        command = table.select(item.id)

        # Then
        approve.sql().compact(command.sql)
        approve.json().mapping(command.payload)  # type: ignore[arg-type]

    def test_should_select_all(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
    ) -> None:
        # When
        command = table.select_all()

        # Then
        approve.sql().compact(command.sql)
        approve.json().mapping(command.payload)  # type: ignore[arg-type]

    def test_should_update(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
        item: T,
    ) -> None:
        # When
        command = table.update(item)

        # Then
        approve.sql().compact(command.sql)
        approve.json().mapping(command.payload)  # type: ignore[arg-type]

    def test_should_delete(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
        item: T,
    ) -> None:
        # Given
        assert hasattr(item, "id")

        # When
        command = table.delete(item.id)

        # Then
        approve.sql().compact(command.sql)
        approve.json().mapping(command.payload)  # type: ignore[arg-type]

    def test_should_delete_all(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
    ) -> None:
        # When
        command = table.delete_all()

        # Then
        approve.sql().compact(command.sql)
        approve.json().mapping(command.payload)  # type: ignore[arg-type]

    def test_should_select_duplicate(
        self,
        approve: ApprovalCase,
        table: SqlTable[T],
        item: T,
    ) -> None:
        # When
        command = table.select_duplicate(item)

        # Then
        approve.sql().compact(command.sql)
        approve.json().mapping(command.payload)  # type: ignore[arg-type]
