from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Self
from uuid import uuid4

from apexdevkit.repository import DatabaseCommand

if TYPE_CHECKING:
    from pytest_apex import ApprovalCase

    from apexdevkit.repository.sql import SqlTable


class SqlTableTester[T](ABC):
    def test(self, approve: ApprovalCase) -> None:
        self.probes.verify(using=approve)

    @property
    def probes(self) -> ApprovalSuite:
        return (
            ApprovalSuite()
            .add(
                name="count_all",
                value=self.table().count_all(),
            )
            .add(
                name="insert",
                value=self.table().insert(self.item()),
            )
            .add(
                name="select",
                value=self.table().select(self.item_id),
            )
            .add(
                name="select_all",
                value=self.table().select_all(),
            )
            .add(
                name="update",
                value=self.table().update(self.item()),
            )
            .add(
                name="delete",
                value=self.table().delete(self.item_id),
            )
            .add(
                name="delete_all",
                value=self.table().delete_all(),
            )
            .add(
                name="select_duplicate",
                value=self.table().select_duplicate(self.item()),
            )
        )

    @abstractmethod
    def table(self) -> SqlTable[T]:
        raise NotImplementedError

    @property
    def item_id(self) -> str:
        return getattr(self.item(), "id", str(uuid4()))

    @abstractmethod
    def item(self) -> T:
        raise NotImplementedError


@dataclass(frozen=True)
class ApprovalSubCase[T]:
    name: str
    value: T


@dataclass(frozen=True)
class ApprovalSuite[T]:
    items: list[ApprovalSubCase[T]] = field(default_factory=list)

    def add(self, name: str, value: T) -> Self:
        self.items.append(ApprovalSubCase(name=name, value=value))

        return self

    def verify(self, using: ApprovalCase) -> None:
        for item in self.items:
            case = using.sub_case(item.name)

            match item.value:
                case DatabaseCommand():
                    case.sql().compact(item.value.sql)
                    case.json().mapping(item.value.payload)
                case Mapping():
                    case.json().mapping(item.value)
                case _:
                    case.plain().compact(item.value)
