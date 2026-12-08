from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import TYPE_CHECKING
from uuid import uuid4

from apexdevkit.repository import DatabaseCommand

if TYPE_CHECKING:
    from pytest_apex import ApprovalCase

    from apexdevkit.repository.sql import SqlTable


class SqlTableTester[T](ABC):
    def test(self, approve: ApprovalCase) -> None:
        for probe in self.probes:
            probe.using(case=approve)

    @property
    def probes(self) -> Iterable[Probe[DatabaseCommand]]:
        yield CommandProbe(
            name="count_all",
            value=self.table().count_all(),
        )
        yield CommandProbe(
            name="insert",
            value=self.table().insert(self.item()),
        )
        yield CommandProbe(
            name="select",
            value=self.table().select(self.item_id),
        )
        yield CommandProbe(
            name="select_all",
            value=self.table().select_all(),
        )
        yield CommandProbe(
            name="update",
            value=self.table().update(self.item()),
        )
        yield CommandProbe(
            name="delete",
            value=self.table().delete(self.item_id),
        )
        yield CommandProbe(
            name="delete_all",
            value=self.table().delete_all(),
        )
        yield CommandProbe(
            name="select_duplicate",
            value=self.table().select_duplicate(self.item()),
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
class Probe[T]:
    name: str
    value: T

    def using(self, case: ApprovalCase) -> None:
        pass

    def with_a(self, fn: Callable[[str, T], None]) -> None:
        fn(self.name, self.value)


@dataclass(frozen=True)
class CommandProbe(Probe[DatabaseCommand]):
    def using(self, case: ApprovalCase) -> None:
        case.sub_case(self.name).sql().compact(self.value.sql)
        case.sub_case(self.name).json().mapping(self.value.payload)  # type: ignore[arg-type]
