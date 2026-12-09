from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any
from unittest.mock import MagicMock

if TYPE_CHECKING:
    from pytest_apex import ApprovalCase


class SqlTableTester(ABC):
    def test_count_all(self, approve: ApprovalCase) -> None:
        self.probe().count_all().verify(using=approve)

    def test_insert(self, approve: ApprovalCase) -> None:
        self.probe().insert().verify(using=approve)

    def test_select(self, approve: ApprovalCase) -> None:
        self.probe().select().verify(using=approve)

    def test_select_all(self, approve: ApprovalCase) -> None:
        self.probe().select_all().verify(using=approve)

    def test_update(self, approve: ApprovalCase) -> None:
        self.probe().update().verify(using=approve)

    def test_delete(self, approve: ApprovalCase) -> None:
        self.probe().delete().verify(using=approve)

    def test_delete_all(self, approve: ApprovalCase) -> None:
        self.probe().delete_all().verify(using=approve)

    def test_select_duplicate(self, approve: ApprovalCase) -> None:
        self.probe().select_duplicate().verify(using=approve)

    def probe(self) -> SqlTableProbe:
        return SqlTableProbe(self.table())

    @abstractmethod
    def table(self) -> Any:
        raise NotImplementedError


@dataclass(frozen=True)
class SqlTableProbe:
    target: Any

    def count_all(self) -> DatabaseCommand:
        assert hasattr(self.target, "count_all")
        return DatabaseCommand(self.target.count_all())

    def insert(self) -> DatabaseCommand:
        assert hasattr(self.target, "insert")
        return DatabaseCommand(self.target.insert(MagicMock()))

    def select(self) -> DatabaseCommand:
        assert hasattr(self.target, "select")
        return DatabaseCommand(self.target.select("42"))

    def select_all(self) -> DatabaseCommand:
        assert hasattr(self.target, "select_all")
        return DatabaseCommand(self.target.select_all())

    def update(self) -> DatabaseCommand:
        assert hasattr(self.target, "update")
        return DatabaseCommand(self.target.update(MagicMock()))

    def delete(self) -> DatabaseCommand:
        assert hasattr(self.target, "delete")
        return DatabaseCommand(self.target.delete("42"))

    def delete_all(self) -> DatabaseCommand:
        assert hasattr(self.target, "delete_all")
        return DatabaseCommand(self.target.delete_all())

    def select_duplicate(self) -> DatabaseCommand:
        assert hasattr(self.target, "select_duplicate")
        return DatabaseCommand(self.target.select_duplicate(MagicMock()))


@dataclass(frozen=True)
class DatabaseCommand:
    value: Any

    def sql(self) -> Any:
        assert hasattr(self.value, "sql"), f"{self.value} has no sql attribute"

        return self.value.sql

    def payload(self) -> Any:
        assert hasattr(self.value, "payload"), f"{self.value} has no payload attribute"

        return self.value.payload

    def verify(self, using: ApprovalCase) -> None:
        using.sql().text(self.sql()).compact().verify()
        using.json().mapping(self.payload()).verify()
