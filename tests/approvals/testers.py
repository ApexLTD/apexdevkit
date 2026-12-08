from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from functools import partial
from typing import TYPE_CHECKING, Any, Self
from uuid import uuid4

from apexdevkit.repository import DatabaseCommand

if TYPE_CHECKING:
    from collections.abc import Callable

    from pytest_apex import ApprovalCase

    from apexdevkit.repository.sql import SqlTable


class SqlTableTester[T](ABC):
    def test(self, approve: ApprovalCase) -> None:
        self.suite().verify(using=approve)

    def suite(self) -> ApprovalSuite[Any]:
        return (
            ApprovalSuite[DatabaseCommand]()
            .count_all(self.table().count_all())
            .insert(self.table().insert(self.item()))
            .select(self.table().select(self.item_id()))
            .select_all(self.table().select_all())
            .update(self.table().update(self.item()))
            .delete(self.table().delete(self.item_id()))
            .delete_all(self.table().delete_all())
            .select_duplicate(self.table().select_duplicate(self.item()))
        )

    @abstractmethod
    def table(self) -> SqlTable[T]:
        raise NotImplementedError

    def item_id(self) -> str:
        return getattr(self.item(), "id", str(uuid4()))

    @abstractmethod
    def item(self) -> T:
        raise NotImplementedError


@dataclass(frozen=True)
class ApprovalSubCase:
    name: str
    value: Any

    method: str = "db_command"

    def verify(self, using: ApprovalCase) -> Self:
        case = using.sub_case(self.name)

        match self.method:
            case "db_command":
                case.sql().compact(getattr(self.value, "sql", ""))
                case.json().mapping(getattr(self.value, "payload", {}))
            case "json":
                case.json().mapping(self.value)
            case "sql":
                case.sql().compact(self.value)
            case _ as target:
                case.plain().compact(str(target))


@dataclass(frozen=True)
class ApprovalSuite[T]:
    items: list[ApprovalSubCase[T]] = field(default_factory=list)

    def __getattr__(self, name: str) -> Callable[..., Self]:
        if name not in ["add", "verify"]:
            return partial(self.add, name)

        return super().__getattribute__(name)  # type: ignore[no-any-return]

    def add(self, name: str, value: T) -> Self:
        self.items.append(ApprovalSubCase(name=name, value=value))

        return self

    def verify(self, using: ApprovalCase) -> Self:
        for item in self.items:
            item.verify(using)

        return self
