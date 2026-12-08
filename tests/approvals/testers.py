from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any
from uuid import uuid4

from apexdevkit.repository import DatabaseCommand

if TYPE_CHECKING:
    from pytest_apex import ApprovalCase

    from apexdevkit.repository.sql import SqlTable


@dataclass(frozen=True)
class VerifyDBCommand:
    case: ApprovalCase
    sub_case: str

    def __call__(self, command: DatabaseCommand) -> None:
        self.case.sub_case(self.sub_case).sql().compact(command.sql)
        self.case.sub_case(self.sub_case).json().mapping(command.payload)  # type: ignore[arg-type]


class SqlTableTester[T](ABC):
    def test(self, approve: ApprovalCase) -> None:
        for probe in self.probe:
            probe.with_a(VerifyDBCommand(case=approve, sub_case=probe.name))

    @property
    def probe(self) -> Iterable[Probe[DatabaseCommand]]:
        return SqlTableProbe(self.table(), self.item())

    @abstractmethod
    def table(self) -> SqlTable[T]:
        raise NotImplementedError

    @abstractmethod
    def item(self) -> T:
        raise NotImplementedError


@dataclass(frozen=True)
class SqlTableProbe:
    table: SqlTable[Any]
    item: Any

    @property
    def item_id(self) -> str:
        return getattr(self.item, "id", str(uuid4()))

    def __iter__(self) -> Iterator[Probe[DatabaseCommand]]:
        yield Probe(self.table.count_all(), name="count_all")
        yield Probe(self.table.insert(self.item), name="insert")
        yield Probe(self.table.select(self.item_id), name="select")
        yield Probe(self.table.select_all(), name="select_all")
        yield Probe(self.table.update(self.item), name="update")
        yield Probe(self.table.delete(self.item_id), name="delete")
        yield Probe(self.table.delete_all(), name="delete_all")
        yield Probe(self.table.select_duplicate(self.item), name="select_duplicate")


@dataclass(frozen=True)
class Probe[T]:
    item: T
    name: str

    def with_a(self, fn: Callable[[T], None]) -> None:
        fn(self.item)
