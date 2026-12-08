from abc import ABC, abstractmethod
from collections.abc import Callable
from uuid import uuid4

import pytest
from pytest_apex import ApprovalCase

from apexdevkit.repository import DatabaseCommand
from apexdevkit.repository.sql import SqlTable

DBCommandVerifier = Callable[[DatabaseCommand], None]


class SqlTableTester[T](ABC):
    def test_should_count(self, verify: DBCommandVerifier) -> None:
        verify(self.table().count_all())

    def test_should_insert(self, verify: DBCommandVerifier) -> None:
        verify(self.table().insert(self.item()))

    def test_should_select(self, verify: DBCommandVerifier) -> None:
        verify(self.table().select(self.item_id()))

    def test_should_select_all(self, verify: DBCommandVerifier) -> None:
        verify(self.table().select_all())

    def test_should_update(self, verify: DBCommandVerifier) -> None:
        verify(self.table().update(self.item()))

    def test_should_delete(self, verify: DBCommandVerifier) -> None:
        verify(self.table().delete(self.item_id()))

    def test_should_delete_all(self, verify: DBCommandVerifier) -> None:
        verify(self.table().delete_all())

    def test_should_select_duplicate(self, verify: DBCommandVerifier) -> None:
        verify(self.table().select_duplicate(self.item()))

    @pytest.fixture
    def verify(self, approve: ApprovalCase) -> DBCommandVerifier:
        def _(command: DatabaseCommand) -> None:
            approve.sql().compact(command.sql)
            approve.json().mapping(command.payload)  # type: ignore[arg-type]

        return _

    @abstractmethod
    def table(self) -> SqlTable[T]:
        raise NotImplementedError

    def item_id(self) -> str:
        return getattr(self.item(), "id", str(uuid4()))

    @abstractmethod
    def item(self) -> T:
        raise NotImplementedError
