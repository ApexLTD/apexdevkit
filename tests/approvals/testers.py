from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any
from unittest.mock import MagicMock

if TYPE_CHECKING:
    from pytest_apex import ApprovalCase

    from apexdevkit.repository import DatabaseCommand


class SqlTableTester(ABC):
    def test_count_all(self, approve: ApprovalCase) -> None:
        approve.db().command(self.probe().count_all()).verify()

    def test_insert(self, approve: ApprovalCase) -> None:
        approve.db().command(self.probe().insert()).verify()

    def test_select(self, approve: ApprovalCase) -> None:
        approve.db().command(self.probe().select()).verify()

    def test_select_all(self, approve: ApprovalCase) -> None:
        approve.db().command(self.probe().select_all()).verify()

    def test_update(self, approve: ApprovalCase) -> None:
        approve.db().command(self.probe().update()).verify()

    def test_delete(self, approve: ApprovalCase) -> None:
        approve.db().command(self.probe().delete()).verify()

    def test_delete_all(self, approve: ApprovalCase) -> None:
        approve.db().command(self.probe().delete_all()).verify()

    def test_select_duplicate(self, approve: ApprovalCase) -> None:
        approve.db().command(self.probe().select_duplicate()).verify()

    def probe(self) -> SqlTableProbe:
        return SqlTableProbe(self.table())

    @abstractmethod
    def table(self) -> Any:
        raise NotImplementedError


@dataclass(frozen=True)
class SqlTableProbe:
    target: Any

    def count_all(self) -> DatabaseCommand:
        return self.target.count_all()

    def insert(self) -> DatabaseCommand:
        return self.target.insert(MagicMock())

    def select(self) -> DatabaseCommand:
        return self.target.select("42")

    def select_all(self) -> DatabaseCommand:
        return self.target.select_all()

    def update(self) -> DatabaseCommand:
        return self.target.update(MagicMock())

    def delete(self) -> DatabaseCommand:
        return self.target.delete("42")

    def delete_all(self) -> DatabaseCommand:
        return self.target.delete_all()

    def select_duplicate(self) -> DatabaseCommand:
        return self.target.select_duplicate(MagicMock())
