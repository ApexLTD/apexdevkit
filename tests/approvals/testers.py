from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING
from unittest.mock import MagicMock
from uuid import uuid4

if TYPE_CHECKING:
    from pytest_apex import ApprovalCase

    from apexdevkit.repository.sql import SqlTable


class SqlTableTester[T](ABC):
    def test_count_all(self, approve: ApprovalCase) -> None:
        approve.db().command(self.table().count_all()).verify()

    def test_insert(self, approve: ApprovalCase) -> None:
        approve.db().command(self.table().insert(self.item())).verify()

    def test_select(self, approve: ApprovalCase) -> None:
        approve.db().command(self.table().select(self.item_id())).verify()

    def test_select_all(self, approve: ApprovalCase) -> None:
        approve.db().command(self.table().select_all()).verify()

    def test_update(self, approve: ApprovalCase) -> None:
        approve.db().command(self.table().update(self.item())).verify()

    def test_delete(self, approve: ApprovalCase) -> None:
        approve.db().command(self.table().delete(self.item_id())).verify()

    def test_delete_all(self, approve: ApprovalCase) -> None:
        approve.db().command(self.table().delete_all()).verify()

    def test_select_duplicate(self, approve: ApprovalCase) -> None:
        approve.db().command(self.table().select_duplicate(self.item())).verify()

    @abstractmethod
    def table(self) -> SqlTable[T]:
        raise NotImplementedError

    def item_id(self) -> str:
        return getattr(self.item(), "id", str(uuid4()))

    def item(self) -> T:
        return MagicMock(id="42")
