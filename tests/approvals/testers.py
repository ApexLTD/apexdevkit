from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any
from uuid import uuid4

if TYPE_CHECKING:
    from pytest_apex import ApprovalCase

    from apexdevkit.repository.sql import SqlTable


class SqlTableTester[T](ABC):
    def test_count_all(self, approve: ApprovalCase) -> None:
        _Verificator(using=approve).verify(self.table().count_all())

    def test_insert(self, approve: ApprovalCase) -> None:
        _Verificator(using=approve).verify(self.table().insert(self.item()))

    def test_select(self, approve: ApprovalCase) -> None:
        _Verificator(using=approve).verify(self.table().select(self.item_id()))

    def test_select_all(self, approve: ApprovalCase) -> None:
        _Verificator(using=approve).verify(self.table().select_all())

    def test_update(self, approve: ApprovalCase) -> None:
        _Verificator(using=approve).verify(self.table().update(self.item()))

    def test_delete(self, approve: ApprovalCase) -> None:
        _Verificator(using=approve).verify(self.table().delete(self.item_id()))

    def test_delete_all(self, approve: ApprovalCase) -> None:
        _Verificator(using=approve).verify(self.table().delete_all())

    def test_select_duplicate(self, approve: ApprovalCase) -> None:
        _Verificator(using=approve).verify(self.table().select_duplicate(self.item()))

    @abstractmethod
    def table(self) -> SqlTable[T]:
        raise NotImplementedError

    def item_id(self) -> str:
        return getattr(self.item(), "id", str(uuid4()))

    @abstractmethod
    def item(self) -> T:
        raise NotImplementedError


@dataclass(frozen=True)
class _Verificator:
    using: ApprovalCase

    def verify(self, value: Any) -> None:
        assert hasattr(value, "sql"), f"{value} has no sql attribute"
        self.using.sql().text(value.sql).compact().verify()

        assert hasattr(value, "payload"), f"{value} has no payload attribute"
        self.using.json().mapping(value.payload).verify()
